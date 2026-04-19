import time
import threading
import pygetwindow as gw
from plyer import notification
import anthropic
from tkinter import *
from tkinter import scrolledtext, messagebox

ANTHROPIC_API_KEY = "api_key" 

FORBIDDEN_KEYWORDS = [
    "youtube", "facebook", "instagram", "tiktok", "reddit", 
    "netflix", "twitter", "x.com", "discord", "twitch", 
    "poki", "coolmathgames", "steam", "spotify"
]

class FocusGuardPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Focus Guard Ultra v2.0")
        self.root.geometry("600x750")
        self.root.configure(bg="#0a0a0a")
        
        self.is_running = False
        self.shame_score = 0
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        
        self.title_label = Label(root, text="SYSTEM: FOCUS GUARD", fg="#ff6a14", bg="#0a0a0a", font=("Courier", 24, "bold"))
        self.title_label.pack(pady=20)

        
        Label(root, text="WHAT IS YOUR PRIMARY MISSION?", fg="#888", bg="#0a0a0a", font=("Courier", 10)).pack()
        self.goal_entry = Entry(root, font=("Courier", 14), bg="#1a1a1a", fg="#ff6e14", insertbackground="#ff7e14", width=40, borderwidth=0)
        self.goal_entry.insert(0, "E.G. 'WRITE REPORT', 'STUDY FOR EXAM', 'CODE PROJECT'")
        self.goal_entry.pack(pady=10)

        
        self.log_area = scrolledtext.ScrolledText(root, height=18, width=70, bg="#000", fg="#ff7a14", font=("Courier", 9), borderwidth=0)
        self.log_area.pack(pady=20, padx=20)
        self.write_to_log("SYSTEM STARTED. AWAITING USER TO BE LOCKED IN...")

        
        self.stats_label = Label(root, text="SHAME SCORE: 0 | STATUS: IDLE", fg="red", bg="#0a0a0a", font=("Courier", 12, "bold"))
        self.stats_label.pack(pady=10)

        
        self.nuclear_mode = BooleanVar()
        self.check_nuclear = Checkbutton(root, text="NUCLEAR OPTION (AUTO-CLOSE DISTRACTIONS)", variable=self.nuclear_mode, 
                                        fg="white", bg="#0a0a0a", selectcolor="#000", font=("Courier", 10), activebackground="#0a0a0a")
        self.check_nuclear.pack()

        
        self.btn_toggle = Button(root, text="INITIALIZE GUARD", command=self.toggle_guard, 
                                 bg="#ff6214", fg="black", font=("Courier", 14, "bold"), width=20, activebackground="#2ecc71")
        self.btn_toggle.pack(pady=25)

    def write_to_log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.log_area.insert(END, f"[{timestamp}] {message}\n")
        self.log_area.see(END)

    def toggle_guard(self):
        if not self.is_running:
            if not self.goal_entry.get():
                messagebox.showwarning("Error", "You must define a mission first.")
                return
            self.is_running = True
            self.btn_toggle.config(text="ABORT MISSION", bg="#ff4444")
            self.write_to_log(f" GUARD ACTIVATED. MISSION: {self.goal_entry.get().upper()}")
            threading.Thread(target=self.monitor_loop, daemon=True).start()
        else:
            self.is_running = False
            self.btn_toggle.config(text="INITIALIZE GUARD", bg="#ff4714")
            self.write_to_log(">> GUARD DEACTIVATED. ANALYZING PERFORMANCE...")
            self.show_summary()

    def get_ai_roast(self, distraction):
        user_goal = self.goal_entry.get()
        try:
            self.write_to_log(f">> ANALYZING DISTRACTION: {distraction}...")
            response = self.client.messages.create(
                model="claude-4-6-sonnet-20240620",
                max_tokens=100,
                messages=[{"role": "user", "content": f"The user's goal is '{user_goal}'. They are currently wasting time on '{distraction}'. Give them a brutal, witty, one-sentence roast to make them feel bad about their choices."}]
            )
            return response.content[0].text
        except Exception as e:
            self.write_to_log(f"API ERROR: {str(e)}")
            return f"Close {distraction} and get back to {user_goal}!"

    def monitor_loop(self):
        while self.is_running:
            try:
                window_title = gw.getActiveWindowTitle()
                if window_title:
                    found = next((k for k in FORBIDDEN_KEYWORDS if k in window_title.lower()), None)
                    
                    if found:
                        self.shame_score += 1
                        self.stats_label.config(text=f"SHAME SCORE: {self.shame_score} | STATUS: DISTRACTED")
                        self.write_to_log(f" ALERT: OPERATION GET BACK TO WORK STARTED [{found.upper()}]")
                        
                        roast = self.get_ai_roast(found)
                        notification.notify(title=" FOCUS GUARD ALERT", message=roast, timeout=10)
                        self.write_to_log(f" AI ROAST: {roast}")

                        if self.nuclear_mode.get():
                            self.write_to_log(" NUCLEAR OPTION ENGAGED. TERMINATING PROCESS...")
                            gw.getActiveWindow().close()
                        
                        
                        time.sleep(15) 
                    else:
                        self.stats_label.config(text=f"SHAME SCORE: {self.shame_score} | STATUS: FOCUSED")
            except Exception as e:
                self.write_to_log(f" MONITOR ERROR: {str(e)}")
            
            time.sleep(3) 

    def show_summary(self):
        grade = "S" if self.shame_score == 0 else "B" if self.shame_score < 3 else "F"
        messagebox.showinfo("MISSION COMPLETE", 
                            f"MISSION: {self.goal_entry.get()}\n"
                            f"SHAME SCORE: {self.shame_score}\n"
                            f"PRODUCTIVITY GRADE: {grade}\n\n"
                            "The Guard is always watching.")

if __name__ == "__main__":
    root = Tk()
    app = FocusGuardPro(root)
    root.mainloop()
