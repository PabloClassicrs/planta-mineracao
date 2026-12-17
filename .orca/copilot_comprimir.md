Tarefa pequena e exata. Não altere geometria, scripts nem outros arquivos.

1. Rode o Blender 5.3 em background com um script temporário em .orca/tmp/comprimir.py:
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "planta.blend/planta_v05.blend" --factory-startup --python-exit-code 1 --python .orca/tmp/comprimir.py
2. O script deve:
   - imprimir len(bpy.data.objects), que deve ser 1436;
   - salvar como planta.blend/PLANTA_FUNCIONAL.blend com bpy.ops.wm.save_as_mainfile(filepath=<caminho absoluto>, compress=True, copy=False).
3. Confira o tamanho de planta.blend/PLANTA_FUNCIONAL.blend. Ele precisa ficar abaixo de 95 MB.
4. Se PLANTA_FUNCIONAL.blend existir com 1436 objetos e menos de 95 MB, apague planta.blend/planta_v05.blend e planta.blend/PLANTA_FUNCIONAL.blend1 (se existir).
5. Informe: tamanho em MB, contagem de objetos e se apagou a v05.
Não faça commit.
