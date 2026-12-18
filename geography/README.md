# 千里江山图 · 庐山鄱湖

[**下载连续地形 GLB**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/Lushan.glb)　·　[**30 秒影片**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/Lushan.mp4)　·　[**保存离线游览 HTML**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/Lushan.html)　·　[地球覆图 KMZ](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/Lushan.kmz)

从鄱阳湖上向西北偏西望去，远岸的长岭就是庐山。沿着山脊向东北走，山势逐渐放低。湖水收成一条狭长的水道，在湖口汇入长江。

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/Lushan.mp4"><img src="images/Passage.webp" alt="鄱阳湖上环望石青山脊，日光移过湖面" width="100%"></a>

## 从画卷到实地

[画心版](../README.md) 的山脊和水道跟随王希孟笔下的构图，纵深由轮廓推演。[故宫博物院的作品说明](https://www.dpm.org.cn/collection/paint/228354.html) 介绍了画家对多点透视的运用。现有依据无法把整幅长卷逐一定位到同一处实景。

这一版选取[江西庐山与相邻的江湖](https://whc.unesco.org/en/list/778/)，让地貌决定构图，保留青绿设色。两版均是连续的三维场景，各自独立。图中山水反映现代地表，无法据此复原北宋的岸线、植被与建筑。没有把画中的亭桥、舟人套在今天的经纬度上。

### 看懂长卷的方向

长卷沿 **298°** 方向看向庐山，向下俯视 4.65°，采用正投影。画面横向跨越约 68.6 公里，**左为南偏西，右为北偏东**。红箭头是视线方向，起点只示意来向。方位角从投影格网北顺时针量起。下图可点开原尺寸。

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/images/Lushan-23400.jpg"><img src="images/Long.jpg" width="100%" alt="横跨庐山山脊的青绿长卷"></a>

[展开 23,400 × 1,000 长卷](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/images/Lushan-23400.jpg)　·　[查看北向方位图](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/images/Orientation.jpg)

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/geography/images/Orientation.jpg"><img src="images/Orientation.jpg" width="100%" alt="经纬网与比例尺，庐山在鄱阳湖以西，长江横贯北部"></a>

## 亲自取景

- **离线游览**　将 Lushan.html 保存到本地，再用支持 WebGL 2 的浏览器打开，图像、地形和相机都在文件内。直接在 GitHub 浏览原文件可能只显示源码。
- **观察方位**　选「全境」让格网北朝上，移动指针或轻点读取最近网格点的 WGS84 经纬度和地表高程。角度显示取整，格网北与真北在本区相差约 0–0.22°。经纬度取四位小数，不能据此推断测量精度。
- **自由转动**　拖动环绕，滚轮或双指缩放，按住 Shift 拖动平移，点罗盘转向北。桌面小图上的白线连着视点与取景中心，点图可重新定位。数字 1–5 选景，空格起停 90 秒游览。
- **Blender**　导入 Lushan.glb。场景中有一张连续的地形网格和一台相机。设置 24 fps，起始帧 0，结束帧 2160，建议画幅 2.35∶1，查看相机「沿湖入江」。在自由视图里将裁剪终点调至 160,000 米以上，用材质预览查看地表。导入后 Blender 将 glTF 坐标转换为 X 东、Y 北、Z 高程。
- **地球覆图**　可在 Google Earth Pro 中打开 Lushan.kmz。它含重投影到 WGS84 的青绿底图、最高网格点、长卷视线和相机地面轨迹。切换覆图可对照底图。应用自己的地形与本项目的高程采样会有差异。

## 影片里的六个视角

[湖上望山](images/Poyang.jpg)　／　[庐山山麓](images/Lushan.jpg)　／　[掠过主脊](images/Crest.jpg)　／　[鄱湖水道](images/Channel.jpg)　／　[江湖交汇](images/Confluence.jpg)　／　[暮色归湖](images/Twilight.jpg)

影片按每镜五秒剪辑，1600 × 680，24 帧每秒，配乐沿用《松间清响》。90 秒连续游览另用一条不断开的飞行路径。离线渲染器依据同一高程场和水体分类绘制，长卷与静帧用 30 米采样，影片和 GLB 用 60 米采样。薄雾、日轮、波光和颜料纹理均为艺术处理，日轮位置不表示真实观测时间或方向。

## 如何核对地形

| 项目 | 取值 |
| --- | --- |
| 地理范围 | 东西 84 km，南北 72 km，6,048 km²。中心 116.10° E、29.51° N |
| 水平基准 | WGS84，局部横轴墨卡托，中央经线 116.10° E，原点纬度 29.51° N，中央尺度 1，平移量 0 |
| 垂直基准 | EGM2008，单位米，垂直放大倍数 1。Copernicus DEM GLO-30 包含树冠和建筑物等表面高度 |
| 地形 | 两块原始瓦片经双线性采样得到 2,801 × 2,401 格点，每隔一点取一个 GLB 顶点。1,682,601 个顶点，3,360,000 个三角面 |
| 水系 | ESA WorldCover 2021 v200 的 10 米分类按众数重采样到 30 米，80 类为永久水体。季节性浅滩、细小支流和水位有不确定性 |
| glTF 坐标 | +X 朝东，−Z 朝北，+Y 为高程。1 个单位为 1 米，四角相对中心为东西 ±42,000 米、南北 ±36,000 米 |
| 校验点 | 60 米网格的最高点在 115.95521° E、29.50072° N，约 1,470 米。30 米格网最大值约 1,472 米。网格采样值与测绘峰高可能有出入 |

GLB 原样保留投影后采样值，局部负值也未截断。HTML 以 5 厘米间隔对这份高程编码，运动时临时减少绘制的顶点，停止后恢复。游览器查询的是最近的 60 米网格点。这些数据供观察地形与创作使用。

## 重建

在 Linux 下安装项目根目录 requirements.txt、GDAL 命令行、curl、GNU Make、g++、FFmpeg 和 Noto CJK 字体。重新生成会覆盖本目录的同名成果。原始栅格由公开数据源下载，SHA-256 记录在 [inputs.sha256](src/inputs.sha256)。

```sh
cd geography
make prepare
make model plates atlas earth
make loop movie
make check
make blender
```

最后一项需要 Blender。prepare 在 data 目录生成地理配准的高程和地表分类 GeoTIFF。earth 还生成可在 GIS 中打开的 data/relief.tif。check 逐点比对模型和格网，核验投影往返、相机净空、影片解码与 KMZ 压缩档。

## 数据署名

[下载来源、许可与处理说明](CREDITS.md)

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium
