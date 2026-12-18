.NOTPARALLEL:
export PYTHONPATH := $(CURDIR)/src
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
.PHONY: all model plates atlas earth movie loop check blender prepare
all: model plates atlas earth loop movie

prepare: data/ready

data/ready: src/relief.py src/prepare.sh src/inputs.sha256
	bash src/prepare.sh
	python3 src/relief.py
	touch $@

landscape.so: src/view.cpp
	$(CXX) -std=c++17 -Ofast -march=native -shared -fPIC $< -o $@

model: data/ready
	python3 src/mesh.py

plates: data/ready landscape.so
	mkdir -p images
	python3 src/chart.py
	python3 -c 'import film; film.plates()'

atlas: data/ready
	test -s images/Poyang.jpg || $(MAKE) plates
	python3 src/atlas.py

earth: data/ready
	python3 src/earth.py

loop: data/ready landscape.so
	mkdir -p images
	python3 src/loop.py

movie: data/ready landscape.so
	python3 ../src/music.py
	cp demo/river.wav data/river.wav
	python3 -c 'import film; film.movie()'

check: data/ready
	python3 src/verify.py
	ffmpeg -loglevel error -xerror -i Lushan.mp4 -f null -
	python3 -m zipfile -t Lushan.kmz

blender:
	blender -b --factory-startup --python-exit-code 1 -P src/blender.py
