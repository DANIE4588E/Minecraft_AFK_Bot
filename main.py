import pyautogui
import threading
import time
from pynput.mouse import Listener
import tkinter as tk
from tkinter import ttk

keymap = {
    '1': 'left',
    '2': 'middle',
    '3': 'right',
    '4': 'x1',
    '5': 'x2'
}

# click_frequency = float(input('Click frequency (0.5s suggested): '))
# press_frequency = float(input('Press frequency (1s suggested): '))
# press_period = float(input('Press period (0.2s suggested): '))
#
# left = input('Left button: ')
# right = input('Right button: ')

stop_flag = threading.Event()

def click():
    global stop_flag
    global auto_click_frequency
    print(auto_click_frequency.val)
    print('bye')
    while not stop_flag.is_set():

        pyautogui.click()
        time.sleep(auto_click_frequency.val)

def press():
    global stop_flag
    dir = True  # True: right, False: left
    while not stop_flag.is_set():
        if dir:
            if strafe_right_key.val[0] == 1:  # Keyboard key
                pyautogui.keyDown(strafe_right_key.val[1])
                print('pressed')
                time.sleep(strafe_period.val)
                print('released')
                pyautogui.keyUp(strafe_right_key.val[1])
            elif strafe_right_key.val[0] == 2:  # Mouse button
                button_name = keymap.get(strafe_right_key.val[1], None)
                if button_name:
                    pyautogui.mouseDown(button=button_name)
                    time.sleep(strafe_period.val)
                    pyautogui.mouseUp(button=button_name)
        else:
            if strafe_left_key.val[0] == 1:  # Keyboard key
                pyautogui.keyDown(strafe_left_key.val[1])
                print('pressed')
                time.sleep(strafe_period.val)
                print('released')
                pyautogui.keyUp(strafe_left_key.val[1])
            elif strafe_left_key.val[0] == 2:  # Mouse button
                button_name = keymap.get(strafe_left_key.val[1], None)
                if button_name:
                    pyautogui.mouseDown(button=button_name)
                    time.sleep(strafe_period.val)
                    pyautogui.mouseUp(button=button_name)
        dir = not dir
        time.sleep(strafe_frequency.val)


def stop_on_right_click(x, y, button, pressed):
    if button.name == 'right' and pressed:
        return False

def main():
    global stop_flag
    stop_flag.clear()

    # Wait to start
    with Listener(on_click=stop_on_right_click) as listener:
        listener.join()

    if auto_click_checkbox.val.get():

        click_thread = threading.Thread(target=click)
        click_thread.start()

    if strafe_checkbox.val.get():
        key_thread = threading.Thread(target=press)
        key_thread.start()

    if move_checkbox.val.get():
        if move_key.val[0] == 1:
            pyautogui.keyDown(move_key.val[1])
        elif move_key.val[0] == 2:
            button_name = keymap.get(move_key.val[1], None)
            if button_name:
                pyautogui.mouseDown(button=button_name)

    # Wait to stop
    with Listener(on_click=stop_on_right_click) as listener:
        listener.join()
    stop_flag.set()

    if move_checkbox.val.get():
        if move_key.val[0] == 1:
            pyautogui.keyUp(move_key.val[1])
        elif move_key.val[0] == 2:
            button_name = keymap.get(move_key.val[1], None)
            if button_name:
                pyautogui.mouseUp(button=button_name)

    if auto_click_checkbox.val.get():
        click_thread.join()

    if strafe_checkbox.val.get():
        key_thread.join()

class NumBox:
    def __init__(self, master, label, default_value, default_width=3):
        self.default_width = default_width

        self.frame = tk.Frame(master)
        self.frame.pack(pady=10, padx=10, anchor='w')

        self.label = tk.Label(self.frame, text=label, font=("Arial", 14))
        self.label.pack(side='left', padx=10)

        validate_cmd = self.frame.register(self.validate_float)

        self.val = default_value

        self.var = tk.StringVar()
        self.num_box = tk.Entry(self.frame, font=("Arial", 14), validate="key", textvariable=self.var, validatecommand=(validate_cmd, "%P"), width=default_width)
        self.num_box.pack(side='left', padx=10)
        self.var.set(str(default_value))

    def validate_float(self, input_text):
        if input_text == "":
            self.val = 0.0
            self.resize(len(input_text))
            return True
        if " " in input_text:
            return False
        try:
            float(input_text)
            self.resize(len(input_text))
            self.val = float(input_text)
            return True
        except ValueError:
            return False

    def resize(self, width):
        if width > self.default_width:
            self.num_box.config(width=width)
        else:
            self.num_box.config(width=self.default_width)

class CheckBox:
    def __init__(self, master, text, elements):
        self.elements = elements

        self.val = tk.BooleanVar(value=False)

        self.checkbox = tk.Checkbutton(master, text=text, variable=self.val, font=("Arial", 14), command=self.toggle_visibility)
        self.checkbox.pack(side='left', anchor='nw', pady=10, padx=10)

        self.toggle_visibility()

    def toggle_visibility(self):
        if self.val.get():  # Checkbox is checked
            for element in self.elements:
                element.pack(anchor='w', pady=10, padx=10)
        else:  # Checkbox is unchecked
            for element in self.elements:
                element.pack_forget()


class KeyBox:
    def __init__(self, master, label, default_value):
        # 0 == None, 1 == Key, 2 == Mouse Button
        self.frame = tk.Frame(master)
        self.frame.pack(pady=10, padx=10, anchor='w')

        self.label = tk.Label(self.frame, text=label, font=("Arial", 14))
        self.label.pack(side='left', padx=10)

        self.val = default_value

        text = ""
        if default_value[0] == 0:
            text = "None"
        elif default_value[0] == 1:
            text = f"Key: {default_value[1]}"
        else:
            text = f"Mouse Button: {default_value[1]}"

        self.key_box = tk.Label(self.frame, text=text, font=("Arial", 14), bg="lightgray", width=15, height=1)
        self.key_box.pack(side='left', padx=10)

        self.key_box.bind("<Enter>", self.on_hover)
        self.key_box.bind("<Leave>", self.on_leave)
        self.key_box.bind("<KeyPress>", self.on_key_press)
        self.key_box.bind("<ButtonPress>", self.on_mouse_press)

    def on_hover(self, event):
        event.widget.focus_set()

    def on_leave(self, event):
        root.focus_set()

    def on_key_press(self, event):
        event.widget.config(text=f"Key: {event.keysym}")
        self.val[0] = 1
        self.val[1] = str(event.keysym)

    def on_mouse_press(self, event):
        event.widget.config(text=f"Mouse Button: {event.num}")
        self.val[0] = 2
        self.val[1] = str(event.num)

class Separator:
    def __init__(self, master, type):
        if type == 'v':
            self.separator = ttk.Separator(master, orient='vertical')
            self.separator.pack(fill='y', padx=10)
        else:
            self.separator = ttk.Separator(master, orient='horizontal')
            self.separator.pack(fill='x', padx=10)




root = tk.Tk()
root.title("Minecraft AFK Bot")

# Auto Click
auto_click_frame = tk.Frame(root)

auto_click_frequency = NumBox(auto_click_frame, "Frequency:", 0.5)
auto_click_checkbox = CheckBox(auto_click_frame, 'Auto Click?', [auto_click_frequency.frame])

auto_click_frame.pack(anchor='w')

Separator(root, 'h')

# Strafe
strafe_frame = tk.Frame(root)

strafe_frequency = NumBox(strafe_frame, "Frequency:", 1.0)
strafe_period = NumBox(strafe_frame, "Period:", 0.2)

strafe_keys_frame = tk.Frame(strafe_frame)

strafe_left_key = KeyBox(strafe_keys_frame, 'Left Key:', [1, 'a'])
strafe_left_key.frame.pack(side='left', padx=10)

strafe_right_key = KeyBox(strafe_keys_frame, 'Right Key:', [1, 'd'])
strafe_right_key.frame.pack(side='left', padx=10)

strafe_keys_frame.pack(anchor="w")

strafe_checkbox = CheckBox(strafe_frame, "Strafe?", [strafe_frequency.frame, strafe_period.frame, strafe_keys_frame])

strafe_frame.pack(anchor='w')

Separator(root, 'h')

# Move
move_frame = tk.Frame(root)

move_key = KeyBox(move_frame, 'Move Key:', [1, 'w'])

move_checkbox = CheckBox(move_frame, "Move?", [move_key.frame])

move_frame.pack(anchor='w')

# Start / Stop
run_frame = tk.Frame(root)
start_button = tk.Button(run_frame, text='Start', width=7, command=main)
start_button.pack(side='right')
run_frame.pack(anchor='se', padx=10, pady=10)

root.mainloop()