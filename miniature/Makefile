.NOTPARALLEL:
export PYTHONPATH := $(CURDIR)/src:$(CURDIR)/../src
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
export CITY_LIB := $(CURDIR)/paint.so
export SHADE_LIB := $(CURDIR)/paint.so
.PHONY: all model scene gallery tour film loop scroll check blender
all: model gallery scroll loop tour film
data/projected: ../geography/src/prepare.sh src/inputs.sha256
	bash ../geography/src/prepare.sh
	python3 ../geography/src/relief.py
	touch $@

demo/cache/t.bin: data/projected src/ground.py
	python3 src/ground.py

demo/cache/land.bin: demo/cache/t.bin src/scene.py src/ornament.py src/craft.py src/patterns.py ../src/world.py ../src/watercity.py
	python3 src/scene.py

scene: demo/cache/land.bin

paint.so: src/brush.py ../src/canal.cpp
	mkdir -p demo
	python3 src/brush.py
	$(CXX) -std=c++17 -Ofast -march=native -shared -fPIC demo/paint.cpp -o $@

Jiangshan.glb: demo/cache/land.bin src/model.py
	python3 src/model.py

model: Jiangshan.glb

media/First.jpg: demo/cache/land.bin paint.so src/plates.py src/showcase.py
	python3 src/showcase.py gallery

gallery: media/First.jpg

demo/shade.npy: demo/cache/land.bin paint.so
	SKIP_PACK=1 python3 -c 'from pack import shade; shade()'

tour: Jiangshan.glb media/First.jpg demo/shade.npy
	python3 src/pack.py

loop: paint.so demo/cache/land.bin
	python3 src/loops.py

scroll: paint.so demo/cache/land.bin
	mkdir -p media
	python3 -c 'import scroll;scroll.wide()'

film: paint.so demo/cache/land.bin
	python3 ../src/music.py
	python3 src/showcase.py movie

check: Jiangshan.glb
	python3 src/audit.py
	ffmpeg -loglevel error -xerror -i Jiangshan.mp4 -f null -

blender:
	blender -b --factory-startup --python-exit-code 1 -P src/validate_blender.py
