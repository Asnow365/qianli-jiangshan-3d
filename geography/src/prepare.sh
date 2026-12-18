#!/usr/bin/env bash
set -euo pipefail
mkdir -p data images checks
for i in 115 116; do
  tile=Copernicus_DSM_COG_10_N29_00_E${i}_00_DEM
  test -s data/D$i.tif || curl -fLsS --retry 3 "https://copernicus-dem-30m.s3.amazonaws.com/$tile/$tile.tif" -o data/D$i.tif
done
test -s data/world.tif || curl -fLsS --retry 3 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N27E114_Map.tif' -o data/world.tif
sha256sum -c src/inputs.sha256
crs='+proj=tmerc +lon_0=116.1 +lat_0=29.51 +k=1 +datum=WGS84 +units=m +no_defs'
gdalbuildvrt -q -overwrite data/dem.vrt data/D115.tif data/D116.tif
for src in dem.vrt world.tif; do
  mode=bilinear
  if [[ $src == world.tif ]]; then mode=mode; fi
  gdalwarp -q -t_srs "$crs" -te -42015 -36015 42015 36015 -tr 30 30 -r "$mode" -overwrite data/$src data/g$src.tif
done
