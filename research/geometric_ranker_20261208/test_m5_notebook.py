"""Submission plumbing gates; no spectra, labels or model fitting."""
import ast
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class NotebookTests(unittest.TestCase):
    def build(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            original={'cells':[{'cell_type':'markdown','source':['B0']}] +
                       [{'cell_type':'code','source':[f'# existing cell {i}\n'], 'outputs':[], 'execution_count':None}
                        for i in range(1,4)]}
            (p/'b0.ipynb').write_text(json.dumps(original))
            (p/'manifest.json').write_text(json.dumps({'files':{'confirm-model.json':'a'*64}}))
            subprocess.run([sys.executable,str(HERE/'build_m5_notebook.py'),str(p/'b0.ipynb'),
                            str(p/'manifest.json'),'m5',str(p/'m5.ipynb')],check=True,capture_output=True)
            return original,json.loads((p/'m5.ipynb').read_text())

    def test_dataset_reference_has_owner_and_slug(self):
        _,nb=self.build()
        tree=ast.parse(''.join(nb['cells'][3]['source']))
        refs=[ast.literal_eval(n.args[1]) for n in ast.walk(tree) if isinstance(n,ast.Call)
              and isinstance(n.func,ast.Name) and n.func.id=='resolve_kaggle_root'
              and len(n.args)>1 and isinstance(n.args[1],ast.Constant)]
        self.assertEqual(refs,['missgigi/voracity-m5-bundle'])

    def test_preserves_b0_setup_and_freezes_m5(self):
        old,new=self.build()
        self.assertEqual(old['cells'][1:3],new['cells'][1:3])
        tree=ast.parse(''.join(new['cells'][3]['source']))
        variant=[ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                 and any(isinstance(t,ast.Name) and t.id=='VARIANT' for t in n.targets)]
        self.assertEqual(variant,['m5'])
        for cell in new['cells'][1:]:
            compile(''.join(cell['source']),'<notebook>','exec')
            self.assertEqual(cell['outputs'],[])

    def test_runtime_requires_pinned_pot_after_install(self):
        _,nb=self.build()
        tree=ast.parse(''.join(nb['cells'][3]['source']))
        # A top-level assertion checks the loaded version after either installation path.
        checks=[ast.unparse(n.test) for n in tree.body if isinstance(n,ast.Assert)]
        self.assertIn("ot.__version__ == '0.9.6'",checks)


if __name__=='__main__': unittest.main()
