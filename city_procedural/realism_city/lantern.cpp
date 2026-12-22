// Standalone process-local GPU preference. No driver settings or registry writes.
extern "C" __declspec(dllexport) unsigned long NvOptimusEnablement=1;
extern "C" __declspec(dllexport) int AmdPowerXpressRequestHighPerformance=1;
extern "C" __declspec(dllimport) int __cdecl Py_Main(int, wchar_t **);
int wmain(int argc,wchar_t **argv){return Py_Main(argc,argv);}

