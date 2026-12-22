"""Run a scene script under the project's process-local Windows graphics preference."""
from pathlib import Path
import os,sys,subprocess
home=Path(__file__).resolve().parent
def compile():
    import shutil
    vs=Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio/Installer/vswhere.exe'
    root=Path(subprocess.check_output([str(vs),'-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath'],text=True).strip())
    vc=root/'VC/Auxiliary/Build/vcvars64.bat'
    lib=Path(sys.base_prefix)/'libs/python312.lib'
    assert vc.exists() and lib.exists() and sys.version_info[:2]==(3,12)
    build=home/'preview_host.cmd'
    build.write_text('@echo off\ncall "'+str(vc)+'" >nul\nif errorlevel 1 exit /b 1\ncl /nologo /EHsc /O2 /MD lantern.cpp "'+str(lib)+'" /Fe:Lantern.exe\n',encoding='ascii')
    subprocess.run([os.environ['COMSPEC'],'/d','/c',build.name],cwd=home,check=True)
def go():
    env=os.environ.copy()
    env.update(PYTHONHOME=sys.base_prefix,PATH=sys.base_prefix+os.pathsep+env.get('PATH',''),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    exe=home/'Lantern.exe'
    if not exe.exists() or sys.argv[1]=='build':compile()
    if sys.argv[1]=='build':return
    src=Path(sys.argv[1]).resolve()
    assert src.is_relative_to(home) and src.suffix=='.py'
    return subprocess.call([str(exe),'-B','-u',str(src),*sys.argv[2:]],cwd=home.parent,env=env)
if __name__=='__main__':sys.exit(go())
