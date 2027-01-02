@echo off
setlocal
for %%s in (tri.vert fill.frag read.frag) do (
  glslangValidator -V --target-env vulkan1.1 %%s -o %%s.spv || exit /b 1
  spirv-val --target-env vulkan1.1 %%s.spv || exit /b 1
)
cl /nologo /EHsc /std:c++17 /I"%VULKAN_SDK%\Include" pass20.cpp /link /LIBPATH:"%VULKAN_SDK%\Lib" vulkan-1.lib || exit /b 1
pass20.exe
