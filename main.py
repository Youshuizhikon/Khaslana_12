import cv2

from PIL import Image, ImageTk
import tkinter as tk


class MainApp(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master
        self.place_holders = []
        self.cards = []
        self.is_delete = False

        # 设置透明度
        self.alpha = 1.0

        self.config(bg='black')
        self.pack()
        self.create_widgets()

    def create_widgets(self):
        # 获取图片
        self.images = []
        for i in range(12):
            pit_image = Image.open(f'cards/{i}.jpeg')
            self.images.append(ImageTk.PhotoImage(pit_image))
            card = tk.Label(self, image=self.images[i], bg='black', name=str(i))
            self.cards.append(card)

        # 设定标签位置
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
            self.is_delete = True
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

            # 使用place移动原组件
            widget.place(x=mx, y=my)
            widget.lift()

            self.alpha = 1.0
            self.destroy_card(event)
        else:
            print('wait')

    def destroy_card(self, event):
        if self.alpha >= 0:
            # 获取图片透明版
            id = event.widget.winfo_name()
            img = Image.open(f"cards/{id}.jpeg")
            img.putalpha(int(self.alpha * 255))

            event.widget.img = ImageTk.PhotoImage(img)
            event.widget['image'] = event.widget.img

            self.alpha -= 0.05
            root.after(50, lambda :self.destroy_card(event))
        else:
            event.widget.destroy()
            self.is_delete = False


root = tk.Tk()
root.geometry('1600x1000+50+25')
root["bg"] = 'black'

app = MainApp(root)
root.mainloop()