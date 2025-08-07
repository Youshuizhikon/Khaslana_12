# Khaslana_12
**作者：*Youshuizhikon***  
**版本：0.5.0**

一个参考崩三开发的基于 Python/Tkinter 开发的崩铁火种交互式卡片互动程序。  
[*演示视频*](
https://www.bilibili.com/video/BV1cSh8znEvT/?share_source=copy_web&vd_source=f0140683cf7b8bfafc9329ba8408045a
)

---
## 功能特点

- 卡片式界面交互
- 视频播放功能
- 音频同步播放
- 卡片透明度动态变化效果

## 技术栈

- Python
- Tkinter (GUI框架)
- OpenCV (视频处理)
- PIL/Pillow (图像处理)
- Threading (多线程音频播放)

## 项目结构
```
Khaslana_12/
├── main.py # 主文件
├── main.spec # 打包需要
├── pyproject.toml # uv包管理文件，下方uv.lock同理
├── README.md
├── uv.lock
│
├── build/
├── cards/ # 卡片图片
├── dist/ # 可执行程序
├── me13/ # 第13个媒体文件
├── sounds/ # 音频文件
└── videos/ # 媒体文件
```

## 运行要求

- Python 3.x
- 需要安装以下依赖：
  - opencv-python
  - Pillow
  - tkinter (通常随Python一起安装)

## 运行方式
```bash
./dist/main.exe
```
第一次进入可能有点慢，稍等片刻

---
## 已知问题
- 音画不同步(恳请大佬援助)
- 可执行文件太大 -> 后续解决

## 题外话
*感谢你们一直以来的付出。*
