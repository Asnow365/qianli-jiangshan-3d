# 千里江山图 · 一桥入画

[**看 30 秒影片**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/Jiangshan.mp4)　·　[**下载完整三维场景 GLB**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/Jiangshan.glb)　·　[**保存离线游览 HTML**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/Jiangshan.html)　·　[**展开湖岸长卷**](https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/media/Lakeshore.jpg)

清早，乌篷船从桥下摇出来。桥头果摊刚刚支起布棚，岸边的屋舍还藏在柳荫里。等船划回沙洲，山色已经转蓝，一盏盏灯沿着长桥亮了起来。

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/Jiangshan.mp4"><img width="100%" src="media/Harbour.webp" alt="青绿山前，画舫与乌篷船在桥阁前随水轻摇"></a>

### 一座桥，两岸人家

镜头从湖面抬起，能看到歇山顶的桥阁、两侧的船埠和树梢上的重楼。跨过沙洲后，村落沿水道散开，山后仍然接着完整的庐山地形。白天与月夜共用一张地形网和同一批布景。

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/media/Mirage.jpg"><img width="100%" src="media/Lamps.webp" alt="月色下的长桥，岸边窗灯映入鄱阳湖"></a>

### 展开湖岸

点开下图可看 21,600 × 2,520 像素的正投影长卷。长卷取景集中在布景最密的西岸与沙洲，横向覆盖约 18.4 公里。完整地理范围在 GLB 和离线游览中保留。

<a href="https://raw.githubusercontent.com/Asnow365/qianli-jiangshan-3d/main/miniature/media/Lakeshore.jpg"><img src="media/Scroll.jpg" width="100%" alt="由南向北展开鄱阳湖西岸，两重沙洲、亭阁、步桥与聚落连成一片"></a>

[全湾](media/Valley.jpg)　／　[桥下行舟](media/Sampan.jpg)　／　[云松水榭](media/Silk.jpg)　／　[果摊](media/Landing.jpg)　／　[临水小村](media/Lake.jpg)　／　[桥上行人](media/Rovers.jpg)　／　[桥阁](media/Gate.jpg)　／　[落日](media/Dusk.jpg)　／　[月下](media/Mirage.jpg)

## 如何看这座微缩江山

**直接看影片**　Jiangshan.mp4 是用模型离线渲染的九个镜头。1536 × 672，24 帧每秒，30 秒，H.264 和 AAC 立体声。沿用本项目原创配乐《松间清响》。倒影、灯晕、薄雾与水波在渲染时合成。

**自己取景**　将 Jiangshan.html 保存到本地后打开，GitHub 的源码预览不能直接运行。文件内嵌了完整模型和着色器，无需联网。建议使用支持 WebGL 2 和 DecompressionStream 的新版浏览器，独立显卡或较新的集成显卡能更流畅地显示密集树冠。

| 操作 | 效果 |
| --- | --- |
| 空格或「沿湖游览」 | 播放或暂停 150 秒连续运镜，拖动时间条选取时刻 |
| 拖动、滚轮或双指 | 环绕、缩放。按住 Shift 拖动可平移 |
| 1 至 6 | 长桥、渔舟、村市、楼阁、群峰、北朝上的全境 |
| N | 日景与月夜切换 |
| H 或双击 | 隐藏或显示界面 |

**编辑三维模型**　用 Blender 导入 Jiangshan.glb，将帧率设为 24，范围设为 0 至 3600，画幅建议 16∶7。切到「沿湖过桥」相机，开启材质预览，必要时将自由视图的裁剪终点提高至 5,400。场景内含一张无缝地形网、可分别选择的布景以及船只摇摆、人物轻微转身和镜头动画。船夫随船运动。没有为行人制作独立寻路。GLB 的水面是静态材质，动态波光见影片和离线版。

## 从两版长卷到这一版

沿用[地理版](../geography/)的投影、山脊走向和水系，从[画心版](../SOURCE.md)读取房屋、桥梁、舟船及行人标记。先把原画中相邻的屋舍按组排列，再在真实岸坡上为每栋房子寻找平整地基。长桥落在两岸都有陆地支撑的水道上，船只留出摇摆空间。人、树与房屋相对山体放大，以便俯看时辨认。花树、摊棚、灯火与日夜变化为这次微缩演绎增绘。

| 层次 | 三维场景 |
| --- | --- |
| 地形 | 庐山、鄱阳湖北部、湖口至长江九江段，84 × 72 公里，连续一体 |
| 房舍亭阁 | 135 座民居、73 座茅舍、21 座亭榭、2 座重楼，共 231 座 |
| 桥与埠 | 7 座桥，含 4 座桥阁，另设 7 处埠头 |
| 舟与人 | 59 艘船，每船一位船夫，另有 136 位村民、商贩与行旅，共 195 人 |
| 林木与湖岸 | 2,679 株松柳、花树与阔叶树，1,322 组岸石或芦苇 |
| 模型 | 一个场景，共享部件展开约 325 万个三角面，单文件约 44.5 MB |

现代数据无法确认画中建筑的宋代原址。[故宫博物院对原作的说明](https://www.dpm.org.cn/collection/paint/228354.html)介绍了多点透视。这里将原画的生活景致重新安排到庐山与鄱阳湖一带，地理版保留原高程采样供对照。

模型的地理底面以东经 116.10°、北纬 29.51° 为中心。glTF 中 +X 朝东、−Z 朝北、+Y 向上，地形每单位代表 30 米。山地按等比缩小，聚落周边用 30 米网格，外围按地势简化至 60、120 或 240 米。为让船贴合水面，把永久水体统一到局部 Y=0，陆地按 (高程米 − 11) / 30 计算，最低抬到 0.085 单位。水岸、浅滩及植被受地表分类和分辨率影响。这个模型适合动画创作，不适合作测绘依据。

## 重建和检查

请保留完整仓库，脚本复用了根目录的画心标记、几何工具、音乐和渲染代码。安装 [地理版依赖](../geography/README.md) 后，在 Linux 下运行以下命令。重建会覆盖同名成果。

```sh
cd miniature
make model
make gallery loop scroll tour film
make check
make blender
```

最后一步需安装 Blender。构建地形会检查边界和欧拉示性数。校验脚本对比最终三角面上的落点，检查桥两端、船的运动采样、相机路径与视频解码。测试覆盖既定游览路径。自由移动相机时仍可能进入树冠或屋内。影片制作期间，南岸一处远村的地形采样进一步加密，最终 GLB 与静帧采用更新后的地面，个别远处地表在影片中可能有细微差别。

[高程、水系来源与许可](../geography/CREDITS.md)

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium
