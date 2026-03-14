import base64
import io
import threading
import os
from socket import *
from customtkinter import *
from PIL import Image
from tkinter import filedialog

class MW(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("400x300")
        self.title("LogiTalk")
        self.username = "Дзіма Колядзенко"
        self.label = None
        self.entry = None
        self.save_btn = None
        self.menu_frame = CTkFrame(self, width=60, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        self.is_sh_m = False
        self.sp_anm_m = -20
        self.btn = CTkButton(self, text="✈", command=self.tgl_sh_m, width=30)
        self.btn.place(x=0, y=0)

        self.ch_fd = CTkScrollableFrame(self)
        self.ch_fd.place(x=0, y=0)

        self.mess_enr = CTkEntry(self, placeholder_text="Введіть повідомлення: ", height=40)
        self.mess_enr.place(x=0, y=0)
        self.send_btn = CTkButton(self, text=">", width=50, height=50, command=self.send_mess)
        self.send_btn.place(x=0, y=0)

        self.open_img = CTkButton(self, text="🎞", width=50, height=50, command=self.open_image)
        self.open_img.place(x=0, y=0)

        self.adaptive()

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('6.tcp.eu.ngrok.io', 16077))
            hello = f"TEXT@{self.username}@...\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_mess, daemon=True).start()
        except Exception as e:
            self.add_mess(f"Не вдалося підключитися: {e}")

    def tgl_sh_m(self):
        if self.is_sh_m:
            self.is_sh_m = False
            self.sp_anm_m = -20
            self.btn.configure(text="💙")
            if self.label: self.label.destroy()
            if self.entry: self.entry.destroy()
            if self.save_btn: self.save_btn.destroy()
        else:
            self.is_sh_m = True
            self.sp_anm_m = 20
            self.btn.configure(text="💛")
            self.label = CTkLabel(self.menu_frame, text="Ім'я")
            self.label.pack(pady=30)
            self.entry = CTkEntry(self.menu_frame, placeholder_text="Ваш нік...")
            self.entry.pack()
            self.save_btn = CTkButton(self.menu_frame, text="Зберегти", command=self.save_name)
            self.save_btn.pack()
        self.sh_m()

    def sh_m(self):
        cur_w = self.menu_frame.winfo_width()
        if self.is_sh_m and cur_w < 200:
            self.menu_frame.configure(width=cur_w + 20)
            self.after(10, self.sh_m)
        elif not self.is_sh_m and cur_w > 60:
            self.menu_frame.configure(width=cur_w - 20)
            self.after(10, self.sh_m)

    def save_name(self):
        new_name = self.entry.get().strip()
        if new_name:
            self.username = new_name
            self.add_mess(f"Ваш новий нік: {self.username}")

    def adaptive(self):
        m_w = self.menu_frame.winfo_width()
        w_w = self.winfo_width()
        w_h = self.winfo_height()

        self.menu_frame.configure(height=w_h)
        self.ch_fd.place(x=m_w, y=0)
        self.ch_fd.configure(width=w_w - m_w - 20, height=w_h - 60)

        y_pos = w_h - 50
        self.send_btn.place(x=w_w - 55, y=y_pos)
        self.open_img.place(x=w_w - 110, y=y_pos)
        self.mess_enr.place(x=m_w + 5, y=y_pos)
        self.mess_enr.configure(width=w_w - m_w - 120)

        self.after(50, self.adaptive)

    def add_mess(self, message, img=None):
        mess_frame = CTkFrame(self.ch_fd, fg_color="gray")
        mess_frame.pack(pady=5, anchor="w", padx=5)
        wr_size = self.ch_fd.winfo_width() - 20
        if img:
            CTkLabel(mess_frame, text=message, wraplength=wr_size, image=img, compound="top").pack(pady=5, padx=10)
        else:
            CTkLabel(mess_frame, text=message, wraplength=wr_size).pack(pady=5, padx=10)

    def send_mess(self):
        message = self.mess_enr.get()
        if message:
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
                self.add_mess(f"{self.username}: {message}")
                self.mess_enr.delete(0, END)
            except:
                self.add_mess("Помилка відправки")

    def recv_mess(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk: break
                buffer += chunk.decode("utf-8", errors="ignore")
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                break
        self.sock.close()

    def handle_line(self, line):
        if not line: return
        parts = line.split("@", 3)
        if parts[0] == "TEXT" and len(parts) >= 3:
            self.add_mess(f"{parts[1]}: {parts[2]}")
        elif parts[0] == "IMAGE" and len(parts) >= 4:
            try:
                img_data = base64.b64decode(parts[3])
                pil_img = Image.open(io.BytesIO(img_data))
                ctk_image = CTkImage(pil_img, size=(200, 200))
                self.add_mess(f"{parts[1]} надіслав фото:", ctk_image)
            except:
                self.add_mess("Помилка отримання фото")

    def open_image(self):
        f_path = filedialog.askopenfilename()
        if not f_path: return
        try:
            with open(f_path, "rb") as f:
                b64_data = base64.b64encode(f.read()).decode()
                name = os.path.basename(f_path)
                data = f"IMAGE@{self.username}@{name}@{b64_data}\n"
                self.sock.sendall(data.encode())
                self.add_mess("Ви надіслали фото:", CTkImage(Image.open(f_path), size=(200, 200)))
        except Exception as e:
            self.add_mess(f"Помилка фото: {e}")


if __name__ == "__main__":
    MW().mainloop()
