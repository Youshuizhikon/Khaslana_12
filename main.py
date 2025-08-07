from cv2 import VideoCapture, CAP_PROP_POS_FRAMES, CAP_PROP_FRAME_COUNT, cvtColor, COLOR_BGR2RGB, CAP_PROP_FPS

from PIL import Image, ImageTk
import tkinter as tk
import winsound
import threading
import time

# 编译准备
import sys, os
def get_path(relative_path):
    try:
        base_path = sys._MEIPASS  # pyinstaller打包后的路径
    except AttributeError:
        base_path = os.path.abspath(".")  # 当前工作目录的路径

    return os.path.normpath(os.path.join(base_path, relative_path))  # 返回实际路径

class MainApp(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master

        self.place_holders = []
        self.cards = []
        self.unplayed_cards = []
        self.inscreen_cards = []
        self.is_playvideo = False
        self.is_delete = False
        self.cid = 0
        self.cap = None
        self.alpha = 1.0  # 初始透明度
        self.fire_seed = 4 # 已经收集的火种数

        self.config(bg='black', highlightbackground='black', width=1600, height=1000)
        self.place(x=0, y=0)
        self.create_widgets()

    def create_widgets(self):
        # 视频画布
        self.video_canvas = tk.Canvas(self, width=1600, height=1000, bg="black", highlightbackground='black')
        self.video_canvas.place(x=0, y=0)

        # 加载卡片图片
        self.images = []
        for i in range(12):
            pit_image = Image.open(get_path(f'cards/{i}.jpeg'))
            self.images.append(ImageTk.PhotoImage(pit_image))
            card = tk.Label(self, image=self.images[i], bg='black', name=str(i))
            self.cards.append(card)
        self.inscreen_cards = self.cards.copy()

        # 卡片布局
        row, column = 0, 0
        for card in self.cards:
            if column == 6:
                row += 1
                column = 0
            card.place(x=100+column*230, y=50+row*410)
            column += 1

        # 绑定点击事件
        self.cards[0].bind_class('Label', "<1>", self.move)

    def move(self, event):
        if not self.is_delete:
            self.is_delete = True
            self.is_playvideo = True
            widget = event.widget
            width = widget.winfo_width()
            height = widget.winfo_height()
            mx = 800 - width // 2
            my = 500 - height // 2

            # 移动卡片到中心
            widget.place(x=mx, y=my)
            widget.lift()

            # 获取组件的id
            cid = widget.winfo_name()

            # 对不同情况的card对象做处理
            self.cards.pop(int(cid))
            self.inscreen_cards.remove(widget)

            self.unplayed_cards = self.inscreen_cards.copy()
            self.cards.insert(int(cid), widget)
            # 隐藏不在播放的card
            for card in self.unplayed_cards:
                card.place_forget()

            # 加载视频
            self.cap = VideoCapture(get_path(f'videos/{cid}.mp4'))

            # 预处理
            self.video_preprocess()
            # 开始播放视频和音频
            self.video_update()
            self.play_audio(cid)

            # 开始透明度变化
            self.destroy_card(event)

    def destroy_card(self, event):
        if self.alpha >= 0.50:
            # 获取当前视频播放进度
            current_frame = self.cap.get(CAP_PROP_POS_FRAMES)
            total_frames = self.cap.get(CAP_PROP_FRAME_COUNT)
            progress = current_frame / total_frames

            # 根据进度计算透明度
            if progress == 1:
                self.alpha = 0.4
            else:
                self.alpha = 1.0 - (0.5 * progress)

            # 更新透明度
            vid = event.widget.winfo_name()
            img = Image.open(get_path(f"cards/{vid}.jpeg"))
            img.putalpha(int(self.alpha * 255))
            event.widget.img = ImageTk.PhotoImage(img)
            event.widget['image'] = event.widget.img

            root.after(100, lambda: self.destroy_card(event))  # 每100ms更新一次
        else:
            # 销毁卡片
            event.widget.destroy()
            self.fire_seed += 1

            self.video_canvas.delete("all")
            print('delete')
            self.video_frame = None  # 释放当前帧的引用
            if self.cap:
                self.cap.release()
                self.cap = None
            self.is_delete = False
            self.is_playvideo = False

            # 恢复隐藏的卡片
            for unpcard in self.unplayed_cards:
                unpcard.place(x=unpcard.winfo_x(), y=unpcard.winfo_y())
            self.unplayed_cards = []

            # 最后的救世主
            if self.fire_seed == 12:
                self.is_playvideo = True
                self.cap = VideoCapture(get_path('me13/13.mp4'))
                # 预处理
                self.video_preprocess()

                self.video_update()
                self.play_audio(12)


    def video_update(self):
        if self.is_playvideo:
            frame_start = time.time() # 记录开始时间

            ret, frame = self.cap.read()
            if ret:
                # 计算当前帧应该出现的时间
                self.expected_frame_time += 1 / 30  # 30 FPS

                frame = cvtColor(frame, COLOR_BGR2RGB)
                self.video_frame = ImageTk.PhotoImage(image=Image.fromarray(frame))
                self.video_canvas.create_image(800, 500, image=self.video_frame)

                # 计算下一帧的延迟
                real_time = time.time() - self.video_start_time
                delay = max(1, int((self.expected_frame_time - real_time) * 1000))
                root.after(delay, self.video_update)
        else:
            if self.fire_seed == 12:
                self.video_frame = None  # 释放当前帧的引用
                if self.cap:
                    self.cap.release()
                    self.cap = None
                self.is_delete = False
                self.is_playvideo = False


    def play_audio(self, id):
        if id == 12:
            wav_file = 'me13/13.WAV'
        else:
            wav_file = f"sounds/{id}.wav"
        threading.Thread(
            target=winsound.PlaySound,
            args=(get_path(wav_file), winsound.SND_FILENAME),
            daemon=True
        ).start()

    def video_preprocess(self):
        # 计算视频总时长（秒）
        total_frames = int(self.cap.get(CAP_PROP_FRAME_COUNT))
        fps = self.cap.get(CAP_PROP_FPS)  # 30 FPS
        video_duration = total_frames / fps  # 视频总时长

        # 计算透明度变化步长（从1.0降到0.5，匹配视频时长）
        self.alpha = 1.0
        steps = int(video_duration * 10)  # 每100ms执行一次
        self.alpha_step = 0.5 / steps  # 每次减少的透明度

        # 记录开始时间
        self.video_start_time = time.time()
        self.expected_frame_time = 0  # 期望的帧时间

root = tk.Tk()
root.title('Khaslana_12')
root.geometry('1550x900+65+25')
root["bg"] = 'black'
app = MainApp(root)
root.mainloop()