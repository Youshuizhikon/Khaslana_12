import cv2

from PIL import Image, ImageTk
import tkinter as tk
import winsound
import threading


class MainApp(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)

        self.master = master
        self.place_holders = []
        self.cards = []

        self.is_playvideo = False
        self.is_delete = False
        self.delay = 15
        self.cid = 0
        self.cap = None

        # 设置透明度
        self.alpha = 1.0

        self.config(bg='black')
        self.pack()
        self.create_widgets()

    def create_widgets(self):
        # 视频画布
        self.video_canvas = tk.Canvas(self, width=1600, height=1000, bg="black")
        self.video_canvas.place(x=0, y=0)

        # 获取图片
        self.images = []
        for i in range(12):
            pit_image = Image.open(f'cards/{i}.jpeg')
            self.images.append(ImageTk.PhotoImage(pit_image))
            card = tk.Label(self, image=self.images[i], bg='black', name=str(i))
            self.cards.append(card)

        # 设定标签位置
        # TODO 修改所有组件为place布局！
        row, column = 0, 0
        for card in self.cards:
            if column == 6:
                row += 1
                column = 0
            card.grid(row=row, column=column, padx=25, pady=50)
            column += 1

        # 事件绑定
        self.cards[0].bind_class('Label', "<1>", self.move)

    def move(self, event):
        if not self.is_delete:
            self.d_t = 0
            self.is_delete = True
            self.is_playvideo = True
            widget = event.widget
            width = widget.winfo_width()
            height = widget.winfo_height()
            mx = 800 - width // 2
            my = 500 - height // 2

            # 获取并保存原始grid位置
            info = widget.grid_info()

            # 创建透明占位符
            place_holder = tk.Frame(self, width=width, height=height, bg='black')
            place_holder.grid(row=info['row'], column=info['column'],
                              padx=25, pady=50)
            self.place_holders.append(place_holder)
            place_holder.grid_forget()

            # 使用place移动原组件
            widget.place(x=mx, y=my)
            widget.lift()

            # 视频播放
            vid = widget.winfo_name()
            self.cap = cv2.VideoCapture(f'videos/{vid}.mp4')
            # 计算时间
            total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)  # 获取帧率
            duration = total_frames / fps  # 计算时长
            self.d_t = 0.5 / duration
            self.video_update()
            # 音频播放
            self.play_audio(vid)

            # 删除处理
            self.alpha = 1.00
            self.destroy_card(event)
        else:
            print('wait')

    def destroy_card(self, event):
        if self.alpha >= 0.50:
            self.is_playvideo = True
            # 获取图片透明版
            vid = event.widget.winfo_name()
            img = Image.open(f"cards/{vid}.jpeg")
            img.putalpha(int(self.alpha * 255))

            event.widget.img = ImageTk.PhotoImage(img)
            event.widget['image'] = event.widget.img

            # 5s一个
            self.alpha -= self.d_t
            root.after(ms=100, func=lambda :self.destroy_card(event))
        else:
            event.widget.destroy()
            self.is_delete = False
            self.is_playvideo = False

    def video_update(self):
        if self.is_playvideo:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # 转PIT
                self.video_frame = ImageTk.PhotoImage(image=Image.fromarray(frame))
                # 画布显示
                self.cid = self.video_canvas.create_image(800, 500, image=self.video_frame)

                root.after(10, self.video_update)
        else:
            if self.cap:
                self.cap.release()
            self.video_canvas.delete("all")
            return 0

    def play_audio(self, id):
        # 在子线程中播放音频（避免阻塞主线程）
        threading.Thread(
            target=winsound.PlaySound,
            args=(f"sounds/{id}.wav", winsound.SND_FILENAME),
            daemon=True  # 主线程结束时自动终止
        ).start()

root = tk.Tk()
root.geometry('1600x1000+50+25')
root["bg"] = 'black'

app = MainApp(root)
root.mainloop()