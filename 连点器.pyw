import tkinter as tk
import pyautogui
import threading
import time
import keyboard
import random
import json
import os
from tkinter import messagebox, filedialog

class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("自动连点器")
        
        # 设置快捷键
        self.root.bind("<Control-r>", lambda e: self.start_recording())
        self.root.bind("<Control-s>", lambda e: self.stop_recording())
        self.root.geometry("500x650")
        
        # 初始化所有变量
        self.is_clicking = False
        self.is_recording = False
        self.click_thread = None
        self.recording_thread = None
        self.click_count = 0
        self.start_time = 0
        self.recording = []
        
        # 位置设置
        self.position_type = "current"  # current/fixed/relative/random
        self.fixed_x = 0
        self.fixed_y = 0
        self.relative_x = 0
        self.relative_y = 0
        self.random_range = 10
        
        # 创建UI界面
        self.create_ui()
        
        # 注册快捷键
        self.root.bind("<F6>", lambda e: self.start_clicking())
        self.root.bind("<F7>", lambda e: self.stop_clicking())
        keyboard.add_hotkey("F6", self.start_clicking)
        keyboard.add_hotkey("F7", self.stop_clicking)
    
    def create_ui(self):
        # 主框架
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 模式选择
        mode_frame = tk.LabelFrame(main_frame, text="模式选择", padx=5, pady=5)
        mode_frame.pack(fill=tk.X, pady=5)
        
        self.mode_var = tk.StringVar(value="mouse")
        tk.Radiobutton(mode_frame, text="鼠标模式", variable=self.mode_var, value="mouse").pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="键盘模式", variable=self.mode_var, value="keyboard").pack(side=tk.LEFT)
        
        # 鼠标设置
        mouse_frame = tk.LabelFrame(main_frame, text="鼠标设置", padx=5, pady=5)
        mouse_frame.pack(fill=tk.X, pady=5)
        
        self.click_button_var = tk.StringVar(value="left")
        tk.Radiobutton(mouse_frame, text="左键", variable=self.click_button_var, value="left").pack(side=tk.LEFT)
        tk.Radiobutton(mouse_frame, text="右键", variable=self.click_button_var, value="right").pack(side=tk.LEFT)
        tk.Radiobutton(mouse_frame, text="中键", variable=self.click_button_var, value="middle").pack(side=tk.LEFT)
        
        # 键盘设置
        keyboard_frame = tk.LabelFrame(main_frame, text="键盘设置", padx=5, pady=5)
        keyboard_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(keyboard_frame, text="按键:").pack(side=tk.LEFT)
        self.key_entry = tk.Entry(keyboard_frame, width=5)
        self.key_entry.pack(side=tk.LEFT)
        
        # 间隔时间
        interval_frame = tk.LabelFrame(main_frame, text="点击间隔(秒)", padx=5, pady=5)
        interval_frame.pack(fill=tk.X, pady=5)
        
        self.interval_entry = tk.Entry(interval_frame)
        self.interval_entry.insert(0, "0.1")
        self.interval_entry.pack(fill=tk.X)
        
        # 控制按钮
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.start_button = tk.Button(button_frame, text="开始(F6)", command=self.start_clicking)
        self.start_button.pack(side=tk.LEFT, expand=True, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="停止(F7)", command=self.stop_clicking, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, expand=True, padx=5)
        
        # 初始状态设置
        self.update_button_states()
        
        # 位置设置
        position_frame = tk.LabelFrame(main_frame, text="点击位置", padx=5, pady=5)
        position_frame.pack(fill=tk.X, pady=5)
        
        self.position_var = tk.StringVar(value="current")
        tk.Radiobutton(position_frame, text="当前位置", variable=self.position_var, value="current").pack(anchor=tk.W)
        tk.Radiobutton(position_frame, text="固定位置", variable=self.position_var, value="fixed").pack(anchor=tk.W)
        
        fixed_frame = tk.Frame(position_frame)
        fixed_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(fixed_frame, text="X:").pack(side=tk.LEFT)
        self.fixed_x_entry = tk.Entry(fixed_frame, width=5)
        self.fixed_x_entry.pack(side=tk.LEFT)
        
        tk.Label(fixed_frame, text="Y:").pack(side=tk.LEFT)
        self.fixed_y_entry = tk.Entry(fixed_frame, width=5)
        self.fixed_y_entry.pack(side=tk.LEFT)
        
        tk.Button(position_frame, text="获取当前位置", command=self.get_click_position).pack(anchor=tk.W)
        
        # 添加快捷键提示标签
        tk.Label(position_frame, text="(快捷键: Ctrl+A)", fg="gray").pack(anchor=tk.W)
        
        # 绑定快捷键Ctrl+A快速添加当前位置到固定坐标
        self.root.bind("<Control-a>", lambda event: self.add_current_position())
        
    def start_clicking(self):
        if not self.is_clicking:
            self.is_clicking = True
            self.click_count = 0
            self.start_time = time.time()
            
            try:
                interval = float(self.interval_entry.get())
            except ValueError:
                interval = 0.1
                
            mode = self.mode_var.get()
            if mode == "mouse":
                button = self.click_button_var.get()
                self.click_thread = threading.Thread(
                    target=self.mouse_click_loop, 
                    args=(interval, button)
                )
            else:
                key = self.key_entry.get().strip().lower() or "a"
                self.click_thread = threading.Thread(
                    target=self.key_press_loop, 
                    args=(interval, key)
                )
            self.click_thread.start()
            
            # 更新按钮状态
            self.update_button_states()
        
    def mouse_click_loop(self, interval, button):
        while self.is_clicking:
            try:
                # 获取点击位置
                x, y = self.get_click_position()
                
                # 执行点击
                if button == "left":
                    pyautogui.click(x, y)
                elif button == "right":
                    pyautogui.rightClick(x, y)
                elif button == "middle":
                    pyautogui.middleClick(x, y)
                
                self.click_count += 1
                
                # 如果正在记录，添加动作到记录列表
                if self.is_recording:
                    self.recording.append({
                        "type": "click",
                        "button": button,
                        "x": x,
                        "y": y,
                        "time": time.time()
                    })
                
                # 等待间隔时间
                time.sleep(interval)
                
            except Exception as e:
                messagebox.showerror("错误", f"鼠标点击出错: {str(e)}")
                self.stop_clicking()
        
    def key_press_loop(self, interval, key):
        while self.is_clicking:
            try:
                # 执行按键
                keyboard.press(key)
                keyboard.release(key)
                
                self.click_count += 1
                
                # 如果正在记录，添加动作到记录列表
                if self.is_recording:
                    self.recording.append({
                        "type": "keypress",
                        "key": key,
                        "time": time.time()
                    })
                
                # 等待间隔时间
                time.sleep(interval)
                
            except Exception as e:
                messagebox.showerror("错误", f"按键出错: {str(e)}")
                self.stop_clicking()
        
    def stop_clicking(self):
        if self.is_clicking:
            self.is_clicking = False
            if self.click_thread and self.click_thread.is_alive():
                self.click_thread.join(timeout=0.5)
            
            # 更新按钮状态
            self.update_button_states()
            
            # 显示统计信息
            duration = time.time() - self.start_time
            messagebox.showinfo(
                "统计信息",
                f"总点击次数: {self.click_count}\n"
                f"运行时间: {duration:.2f}秒\n"
                f"平均频率: {self.click_count/max(duration,0.1):.2f}次/秒"
            )
        # [完整停止点击代码...]
        
    def get_click_position(self):
        position_type = self.position_var.get()
        
        if position_type == "current":
            return pyautogui.position()
        elif position_type == "fixed":
            try:
                x = int(self.fixed_x_entry.get())
                y = int(self.fixed_y_entry.get())
                return (x, y)
            except ValueError:
                messagebox.showerror("错误", "请输入有效的坐标数字")
                return pyautogui.position()
                
    def add_current_position(self):
        """将当前鼠标位置添加到固定坐标输入框"""
        x, y = pyautogui.position()
        self.fixed_x_entry.delete(0, tk.END)
        self.fixed_x_entry.insert(0, str(x))
        self.fixed_y_entry.delete(0, tk.END)
        self.fixed_y_entry.insert(0, str(y))
        self.position_var.set("fixed")
        return pyautogui.position()
        
    def get_click_position(self):
        position_type = self.position_var.get()
        
        if position_type == "current":
            return pyautogui.position()
        elif position_type == "fixed":
            try:
                x = int(self.fixed_x_entry.get())
                y = int(self.fixed_y_entry.get())
                return (x, y)
            except ValueError:
                messagebox.showerror("错误", "请输入有效的坐标数字")
                return pyautogui.position()
        elif position_type == "relative":
            current_x, current_y = pyautogui.position()
            return (current_x + self.relative_x, current_y + self.relative_y)
        elif position_type == "random":
            current_x, current_y = pyautogui.position()
            rand_x = random.randint(-self.random_range, self.random_range)
            rand_y = random.randint(-self.random_range, self.random_range)
            return (current_x + rand_x, current_y + rand_y)
        else:
            return pyautogui.position()
        
    def start_recording(self):
        if not self.is_recording:
            self.is_recording = True
            self.recording = []
            
            # 更新按钮状态
            self.record_button.config(state=tk.DISABLED)
            self.stop_record_button.config(state=tk.NORMAL)
            self.play_button.config(state=tk.DISABLED)
            
            # 启动记录线程
            self.recording_thread = threading.Thread(target=self.record_actions)
            self.recording_thread.start()
            
            messagebox.showinfo("提示", "开始记录鼠标和键盘动作... (快捷键: Ctrl+R)")
        
    def stop_recording(self):
        if self.is_recording:
            self.is_recording = False
            
            # 确保记录线程安全停止
            if self.recording_thread and self.recording_thread.is_alive():
                self.recording_thread.join(timeout=1.0)
                if self.recording_thread.is_alive():
                    self.recording_thread = None
            
            # 更新UI状态
            self.record_button.config(state=tk.NORMAL)
            self.stop_record_button.config(state=tk.DISABLED)
            self.play_button.config(state=tk.NORMAL if self.recording else tk.DISABLED)
            
            # 如果记录不为空，询问是否保存
            if self.recording:
                save = messagebox.askyesno("保存记录", 
                    f"记录包含{len(self.recording)}个动作，是否保存？ (快捷键: Ctrl+S)")
                if save:
                    self.save_recording()
            else:
                messagebox.showinfo("提示", "没有记录到任何动作")
        
    def record_actions(self):
        while self.is_recording:
            try:
                # 记录当前鼠标位置
                x, y = pyautogui.position()
                self.recording.append({
                    "type": "position",
                    "x": x,
                    "y": y,
                    "time": time.time()
                })
                
                # 检查鼠标点击
                if pyautogui.mouseDown(button="left"):
                    self.recording.append({
                        "type": "click",
                        "button": "left",
                        "x": x,
                        "y": y,
                        "time": time.time()
                    })
                elif pyautogui.mouseDown(button="right"):
                    self.recording.append({
                        "type": "click",
                        "button": "right",
                        "x": x,
                        "y": y,
                        "time": time.time()
                    })
                elif pyautogui.mouseDown(button="middle"):
                    self.recording.append({
                        "type": "click",
                        "button": "middle",
                        "x": x,
                        "y": y,
                        "time": time.time()
                    })
                
                # 短暂休眠避免CPU占用过高
                time.sleep(0.05)
                
            except Exception as e:
                messagebox.showerror("记录错误", f"记录过程中出错: {str(e)}")
                self.stop_recording()
        
    def update_button_states(self):
        """更新所有按钮的状态"""
        # 控制按钮状态
        if hasattr(self, 'start_button'):
            self.start_button.config(state=tk.NORMAL if not self.is_clicking else tk.DISABLED)
        if hasattr(self, 'stop_button'):
            self.stop_button.config(state=tk.NORMAL if self.is_clicking else tk.DISABLED)
        

        
    def play_recording(self):
        if not self.recording:
            messagebox.showwarning("警告", "没有可回放的记录")
            return
            
        # 更新按钮状态
        self.update_button_states()
        
        # 启动回放线程避免UI阻塞
        threading.Thread(target=self._play_recording_thread).start()
    
    def _play_recording_thread(self):
        try:
            # 计算总时间
            start_time = self.recording[0]["time"]
            end_time = self.recording[-1]["time"]
            total_time = end_time - start_time
            
            # 开始回放
            last_time = time.time()
            for i, action in enumerate(self.recording):
                if i > 0:
                    # 更精确的时间控制
                    delay = max(0, (action["time"] - self.recording[i-1]["time"]) - (time.time() - last_time))
                    time.sleep(delay)
                last_time = time.time()
                
                if action["type"] == "click":
                    if action["button"] == "left":
                        pyautogui.click(action["x"], action["y"])
                    elif action["button"] == "right":
                        pyautogui.rightClick(action["x"], action["y"])
                    elif action["button"] == "middle":
                        pyautogui.middleClick(action["x"], action["y"])
                elif action["type"] == "keypress":
                    keyboard.press(action["key"])
                    keyboard.release(action["key"])
                
            messagebox.showinfo("完成", f"回放完成，总时长: {total_time:.2f}秒")
            
        except Exception as e:
            messagebox.showerror("回放错误", f"回放过程中出错: {str(e)}")
        finally:
            # 更新按钮状态
            self.update_button_states()

if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClicker(root)
    
    # 窗口关闭时自动停止所有线程
    def on_closing():
        if hasattr(app, 'is_clicking') and app.is_clicking:
            app.stop_clicking()
        if hasattr(app, 'is_recording') and app.is_recording:
            app.stop_recording()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()