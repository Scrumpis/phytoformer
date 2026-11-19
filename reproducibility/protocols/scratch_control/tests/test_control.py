"""CPU tests: prevent pretraining contamination, scheduler drift and test-based selection."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from control import choose_candidate, checkpoint_improves, numerical_boundary


def test_selection_uses_validation_only_and_deterministic_tie():
    a = {'candidate': 'A', 'best_validation_nll': 3.0}
    b = {'candidate': 'B', 'best_validation_nll': 2.0}
    assert choose_candidate([a, b])['candidate'] == 'B'
    b['best_validation_nll'] = 3.0
    assert choose_candidate([b, a])['candidate'] == 'A'
    b['best_validation_nll'] = float('nan')
    with pytest.raises(ValueError):
        choose_candidate([a, b])


def test_save_rule_keeps_canonical_min_delta_semantics():
    assert checkpoint_improves(10., 9.998, .001)
    assert not checkpoint_improves(10., 9.9995, .001)


def test_suppressed_updates_are_counted_separately_from_successes():
    state = {'attempted': 0, 'successful': 0, 'suppressed': 0, 'consecutive': 0}
    assert not numerical_boundary(state, False, 32768.)
    assert state == {'attempted': 1, 'successful': 0, 'suppressed': 1, 'consecutive': 1}
    assert numerical_boundary(state, True, 32768.)
    assert state['successful'] == 1 and state['consecutive'] == 0
    for _ in range(7):
        numerical_boundary(state, False, 128.)
    with pytest.raises(RuntimeError, match='FP16'):
        numerical_boundary(state, False, 64.)


def test_canonical_partial_group_retains_microbatch_mean():
    from training_utils import AccumulationState
    state=AccumulationState(8)
    for n in [2,2,2,2,1]:
        assert not state.add(n)
    assert state.examples==9 and state.gradient_scale_correction==8/5


def test_per_track_nll_matches_analytical_zero_count_and_keeps_channels():
    import numpy as np
    from compare import per_track_nll, summarize
    pred=np.array([[[2.,3.],[4.,7.]]],dtype=np.float32)
    target=np.zeros_like(pred)
    np.testing.assert_allclose(per_track_nll(pred,target),[3.,5.])


def test_training_commands_cannot_evaluate_test_and_only_lr_differs():
    import launch
    a=launch.configuration('A');b=launch.configuration('B')
    assert {k for k in a if a[k]!=b[k]}=={'candidate','run_name','learning_rate'}
    for candidate in ('A','B'):
        cmd=launch.training_command(candidate)
        # Check the actual options and data globs; a directory named revalidation
        # is not a request to evaluate held-out data.
        assert not any(x.startswith(('--test', '--eval')) for x in cmd)
        assert Path(cmd[cmd.index('--train_glob')+1]).name == 'train-*.tfr'
        assert Path(cmd[cmd.index('--valid_glob')+1]).name == 'valid-*.tfr'
        assert cmd[cmd.index('--initialization')+1]=='random'
        assert cmd[cmd.index('--seed')+1]=='42'


def test_baseline_data_loss_and_augmentation_are_ast_identical():
    import ast
    root=Path(__file__).resolve().parents[1]
    old=ast.parse((root/'baseline/finetune_enformer.py').read_text())
    new=ast.parse((root/'trainer.py').read_text())
    def cls(tree):
        return next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='EnformerTFRecordDataset')
    assert ast.dump(cls(old))==ast.dump(cls(new))
    for name in ['poisson','plateau','warmup']:
        def assign(tree):
            return next(n for n in tree.body if isinstance(n,ast.Assign) and
                        any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
        assert ast.dump(assign(old))==ast.dump(assign(new))


def test_actual_optimizer_posthook_distinguishes_gradscaler_suppression(tmp_path):
    # CPU GradScaler exercises the actual hook without model/data training.
    import torch
    from diagnostics import Recorder
    p=torch.nn.Parameter(torch.tensor([1.]))
    optimizer=torch.optim.Adam([p],lr=0.)
    scaler=torch.amp.GradScaler('cpu')
    rec=Recorder(tmp_path,optimizer)
    for overflow in [True,False]:
        optimizer.zero_grad(set_to_none=True)
        scaler.scale(p.sum()).backward()
        if overflow:p.grad.fill_(float('inf'))
        before=rec.actual_steps;scale=scaler.get_scale()
        scaler.unscale_(optimizer);scaler.step(optimizer);scaler.update()
        assert rec.boundary(before,scale,scaler.get_scale(),0.,1)==(not overflow)
    assert rec.counts['attempted']==2 and rec.counts['successful']==1 and rec.counts['suppressed']==1


@pytest.mark.parametrize('partial_group',[False,True])
def test_actual_trainer_matches_canonical_warmup_and_optimizer_with_diagnostics(tmp_path,partial_group):
    import ast
    import types
    import torch
    from diagnostics import Recorder
    from training_utils import AccumulationState,rescale_gradients
    root=Path(__file__).resolve().parents[1]
    results=[];callsites=[]
    for source in ['baseline/finetune_enformer.py','trainer.py']:
        tree=ast.parse((root/source).read_text())
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='perform_optimizer_update')
        loop=next(n for n in tree.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='epoch')
        condition='accumulation.has_gradients' if partial_group else 'accumulation.add(seq.shape[0])'
        branch=next(n for n in ast.walk(loop) if isinstance(n,ast.If) and ast.unparse(n.test)==condition)
        callsites.append(ast.dump(branch))
        model=torch.nn.Linear(1,1,bias=False)
        with torch.no_grad():model.weight.fill_(1.)
        optimizer=torch.optim.Adam(model.parameters(),lr=2e-4)
        scaler=torch.amp.GradScaler('cpu')
        warmup=torch.optim.lr_scheduler.LambdaLR(optimizer,lambda s:min(1,s/625))
        recorder=Recorder(tmp_path,optimizer)
        namespace=dict(torch=torch,model=model,optimizer=optimizer,scaler=scaler,recorder=recorder,
            global_step=0,warmup=warmup,args=types.SimpleNamespace(warmup_steps=625),epoch=0,
            rescale_gradients=rescale_gradients,seq=torch.zeros(1))
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'actual_trainer_update','exec'),namespace)
        boundary=compile(ast.Module(body=[branch],type_ignores=[]),'actual_trainer_callsite','exec')
        rates=[]
        for step in range(627):
            scaler.scale(model.weight.sum()/8).backward()
            if step in [0,623,624,626]:model.weight.grad.fill_(float('inf'))
            accumulation=AccumulationState(8)
            for _ in range(5 if partial_group else 7):accumulation.add(1)
            namespace['accumulation']=accumulation
            exec(boundary,namespace)
            rates.append(optimizer.param_groups[0]['lr'])
            assert namespace['global_step']==step+1
            assert warmup.last_epoch==min(step+1,625)
        if source=='trainer.py':
            assert recorder.counts==dict(attempted=627,successful=623,suppressed=4,consecutive=1)
        results.append((rates,model.weight.detach().clone(),optimizer.state_dict(),scaler.state_dict()))
    # Same original callsite for both full and final-partial groups; diagnostics
    # do not change LR, parameters, Adam moments or GradScaler state.
    assert callsites[0]==callsites[1]
    assert results[0][0]==results[1][0]
    assert results[1][0][0]==pytest.approx(2e-4/625)
    assert results[1][0][624:]==[2e-4]*3
    torch.testing.assert_close(results[0][1],results[1][1],rtol=0,atol=0)
    assert results[0][2]['param_groups']==results[1][2]['param_groups']
    for k,v in results[0][2]['state'][0].items():
        torch.testing.assert_close(v,results[1][2]['state'][0][k],rtol=0,atol=0)
    assert results[0][3]==results[1][3]


def test_resume_bundle_preserves_epoch_rng_optimizer_scaler_and_selection(tmp_path):
    import json
    import torch
    from diagnostics import Recorder
    (tmp_path/'config.json').write_text('{}')
    model=torch.nn.Linear(1,1)
    opt=torch.optim.Adam(model.parameters())
    scaler=torch.amp.GradScaler('cpu')
    warm=torch.optim.lr_scheduler.LambdaLR(opt,lambda s:1.)
    plateau=torch.optim.lr_scheduler.ReduceLROnPlateau(opt)
    rec=Recorder(tmp_path,opt)
    rec.counts.update(attempted=3,successful=2,suppressed=1)
    rec.actual_steps=2
    rec.epoch(1,3.,2.,237,23,2.,0,model,opt,scaler,warm,plateau,True,'random')
    state=torch.load(tmp_path/'last_resume_state.pt',map_location='cpu',weights_only=False)
    assert {'model','optimizer','scaler','warmup','plateau','python_rng','numpy_rng',
            'torch_rng','cuda_rng','best_val_loss','early_stop_counter','history'} <= state.keys()
    assert state['next_epoch']==2 and state['next_record']==0 and state['best_epoch']==1
    assert state['global_step']==3 and state['counters']['successful']==2


def test_incomplete_or_failed_candidates_cannot_be_selected(tmp_path,monkeypatch):
    import launch
    monkeypatch.setattr(launch,'run_dir',lambda c:tmp_path/c)
    with pytest.raises(FileNotFoundError):launch.eligible_records()


def test_corrupted_dataset_hash_fails_before_model_construction(monkeypatch):
    import control
    monkeypatch.setattr(control,'sha',lambda path:'incorrect')
    with pytest.raises(ValueError,match='dataset hash mismatch'):control.verify_data()


def test_summary_delta_direction_and_equal_and_undefined_counts():
    from compare import summarize
    rows=[]
    for delta in [1.,0.,-1.,float('nan')]:
        rows.append({k:delta for k in ['scratch_pearson','finetuned_pearson','delta_r',
            'scratch_spearman','finetuned_spearman','delta_rho','scratch_poisson_nll','finetuned_poisson_nll','delta_nll']})
    assert summarize(rows)['finetuned_better_equal_worse']==dict(better=1,equal=1,worse=1,undefined=1)
