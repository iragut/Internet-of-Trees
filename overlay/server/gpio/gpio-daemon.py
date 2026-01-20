#!/usr/bin/env python3

import os
import json
import time
import random
import signal

try:
    import gpiod
    GPIOD_AVAILABLE = True
except ImportError:
    GPIOD_AVAILABLE = False

GPIO_CHIP = "gpiochip0"
GPIO_COUNT = 20
STATE_FILE = "/tmp/gpio_state.json"
COMMAND_FILE = "/tmp/gpio_command"
STEP_INTERVAL = 0.5  # 500ms

class GPIOController:
    def __init__(self):
        self.states = [0] * GPIO_COUNT
        self.chip = None
        self.lines = None
        
        if GPIOD_AVAILABLE:
            try:
                self.chip = gpiod.Chip(GPIO_CHIP)
                self.lines = self.chip.get_lines(list(range(GPIO_COUNT)))
                self.lines.request(
                    consumer="gpio-daemon",
                    type=gpiod.LINE_REQ_DIR_OUT,
                    default_vals=[0] * GPIO_COUNT
                )
                print(f"GPIO initialized on {GPIO_CHIP}")
            except Exception as e:
                print(f"GPIO init failed: {e}")
                self.chip = None
    
    def set_all(self, states):
        self.states = states[:]
        if self.lines:
            try:
                self.lines.set_values(self.states)
            except:
                pass
    
    def clear(self):
        self.states = [0] * GPIO_COUNT
        if self.lines:
            try:
                self.lines.set_values(self.states)
            except:
                pass
    
    def cleanup(self):
        self.clear()
        if self.lines:
            self.lines.release()
        if self.chip:
            self.chip.close()


class Daemon:
    def __init__(self):
        self.gpio = GPIOController()
        self.running_animation = False
        self.pattern = "random"
        self.alive = True
        self.step = 0
        
        signal.signal(signal.SIGTERM, self._stop)
        signal.signal(signal.SIGINT, self._stop)
    
    def _stop(self, *args):
        self.alive = False
    
    def save_state(self):
        state = {
            "gpios": self.gpio.states,
            "running": self.running_animation,
            "pattern": self.pattern
        }
        try:
            with open(STATE_FILE, 'w') as f:
                json.dump(state, f)
        except:
            pass
    
    def check_commands(self):
        if not os.path.exists(COMMAND_FILE):
            return
        try:
            with open(COMMAND_FILE, 'r') as f:
                cmd = json.load(f)
            os.remove(COMMAND_FILE)
            
            if cmd.get("command") == "start":
                self.running_animation = True
            elif cmd.get("command") == "stop":
                self.running_animation = False
                self.gpio.clear()
            elif cmd.get("command") == "pattern":
                self.pattern = cmd.get("pattern", "random")
                self.running_animation = True
            elif cmd.get("command") == "toggle":
                gpio_id = cmd.get("gpio", 0)
                if 0 <= gpio_id < GPIO_COUNT:
                    self.running_animation = False
                    current = self.gpio.states[gpio_id]
                    self.gpio.states[gpio_id] = 0 if current else 1
                    self.gpio.set_all(self.gpio.states)
        except:
            pass
    
    def animate(self):
        if not self.running_animation:
            return
        
        states = [0] * GPIO_COUNT
        
        if self.pattern == "random":
            for i in range(GPIO_COUNT):
                states[i] = 1 if random.random() > 0.4 else 0
        
        elif self.pattern == "wave":
            wave_pos = self.step % GPIO_COUNT
            for i in range(GPIO_COUNT):
                if i >= wave_pos and i < wave_pos + 3:
                    states[i] = 1
                elif wave_pos + 3 > GPIO_COUNT and i < (wave_pos + 3) % GPIO_COUNT:
                    states[i] = 1
        
        self.gpio.set_all(states)
        self.step += 1
    
    def run(self):
        print("GPIO Daemon started")
        while self.alive:
            self.check_commands()
            self.animate()
            self.save_state()
            time.sleep(STEP_INTERVAL)
        
        self.gpio.cleanup()
        print("GPIO Daemon stopped")


if __name__ == "__main__":
    Daemon().run()