import os
import sys
import time
import csv
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

def get_platform_exe_extension():
    return ".exe" if sys.platform.startswith("win") else ""

def clean_output(text):
    lines = text.replace('\r\n', '\n').split('\n')
    cleaned_lines = [line.rstrip() for line in lines]
    while cleaned_lines and cleaned_lines[-1] == "":
        cleaned_lines.pop()
    return "\n".join(cleaned_lines)

class AutoJudgeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Judge System - EdTech & Competitive Programming")
        self.root.geometry("850x650")
        self.root.configure(padx=10, pady=10)

        # --- Tiêu đề & Thông tin Tác giả ---
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill="x", pady=(0, 10))
        
        lbl_title = ttk.Label(header_frame, text="🤖 HỆ THỐNG CHẤM BÀI TỰ ĐỘNG (AUTO JUDGE)", font=("Arial", 12, "bold"))
        lbl_title.pack(anchor="w")
        
        lbl_author = ttk.Label(header_frame, text="Developed by Đinh Tuấn Minh", font=("Arial", 9, "italic"), foreground="gray")
        lbl_author.pack(anchor="w")
        self.root.configure(padx=10, pady=10)

        # Biến lưu trữ đường dẫn
        self.submissions_dir = tk.StringVar(value=str(Path.cwd() / "submissions"))
        self.testcases_dir = tk.StringVar(value=str(Path.cwd() / "testcases"))
        self.time_limit = tk.DoubleVar(value=1.0)
        
        self.create_widgets()

    def create_widgets(self):
        # --- Khung cấu hình ---
        config_frame = ttk.LabelFrame(self.root, text="Cấu hình hệ thống", padding=10)
        config_frame.pack(fill="x", pady=(0, 10))

        # Chọn thư mục bài nộp
        ttk.Label(config_frame, text="Thư mục Code:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.submissions_dir, width=60).grid(row=0, column=1, padx=10)
        ttk.Button(config_frame, text="Chọn", command=self.browse_submissions).grid(row=0, column=2)

        # Chọn thư mục Testcase
        ttk.Label(config_frame, text="Thư mục Testcase:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.testcases_dir, width=60).grid(row=1, column=1, padx=10)
        ttk.Button(config_frame, text="Chọn", command=self.browse_testcases).grid(row=1, column=2)

        # Time Limit & Nút chấm bài
        ttk.Label(config_frame, text="Time Limit (s):").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.time_limit, width=10).grid(row=2, column=1, sticky="w", padx=10)
        
        self.btn_judge = ttk.Button(config_frame, text="🚀 BẮT ĐẦU CHẤM ĐIỂM", command=self.start_judging)
        self.btn_judge.grid(row=2, column=2, pady=10)

        # --- Khung hiển thị kết quả (Bảng) ---
        result_frame = ttk.LabelFrame(self.root, text="Bảng xếp hạng", padding=10)
        result_frame.pack(fill="both", expand=True)

        columns = ("name", "score", "time", "details")
        self.tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=10)
        self.tree.heading("name", text="Thí sinh")
        self.tree.heading("score", text="Điểm số")
        self.tree.heading("time", text="Tổng thời gian (s)")
        self.tree.heading("details", text="Chi tiết Testcases")
        
        self.tree.column("name", width=150)
        self.tree.column("score", width=80, anchor="center")
        self.tree.column("time", width=120, anchor="center")
        self.tree.column("details", width=400)
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # --- Log trạng thái ---
        self.lbl_status = ttk.Label(self.root, text="Trạng thái: Sẵn sàng", foreground="blue")
        self.lbl_status.pack(anchor="w", pady=5)

    def browse_submissions(self):
        folder = filedialog.askdirectory()
        if folder: self.submissions_dir.set(folder)

    def browse_testcases(self):
        folder = filedialog.askdirectory()
        if folder: self.testcases_dir.set(folder)

    def update_status(self, message):
        self.lbl_status.config(text=f"Trạng thái: {message}")
        self.root.update_idletasks()

    def start_judging(self):
        self.btn_judge.config(state="disabled")
        # Xóa dữ liệu cũ trên bảng
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Chạy logic chấm điểm trong một luồng riêng để không làm đơ giao diện
        threading.Thread(target=self.judge_logic, daemon=True).start()

    def judge_logic(self):
        sub_dir = Path(self.submissions_dir.get())
        test_dir = Path(self.testcases_dir.get())
        t_limit = self.time_limit.get()

        if not sub_dir.exists() or not test_dir.exists():
            messagebox.showerror("Lỗi", "Đường dẫn thư mục không hợp lệ!")
            self.root.after(0, lambda: self.btn_judge.config(state="normal"))
            return

        inputs = sorted(list(test_dir.glob("*.in")))
        test_pairs = [(inp, inp.with_suffix('.out')) for inp in inputs if inp.with_suffix('.out').exists()]
        
        total_tests = len(test_pairs)
        if total_tests == 0:
            messagebox.showerror("Lỗi", "Không tìm thấy bộ Testcase (.in và .out) nào!")
            self.root.after(0, lambda: self.btn_judge.config(state="normal"))
            return

        self.update_status(f"Đang chấm bài với {total_tests} test cases...")
        results_data = []

        for source_file in sub_dir.glob("*.cpp"):
            student_name = source_file.stem
            self.update_status(f"Đang chấm bài của: {student_name}")
            
            exe_path = source_file.with_name(student_name + get_platform_exe_extension())
            
            # Biên dịch
            compile_cmd = ["g++", "-O2", str(source_file), "-o", str(exe_path)]
            try:
                comp_res = subprocess.run(compile_cmd, capture_output=True, text=True)
                if comp_res.returncode != 0:
                    results_data.append({"name": student_name, "score": 0.0, "time": 0.0, "details": "CE (Compile Error)"})
                    continue
            except Exception:
                messagebox.showerror("Lỗi", "Không tìm thấy g++. Vui lòng cài đặt và thêm vào PATH.")
                break

            correct_count = 0
            total_time = 0.0
            details = []

            # Chạy qua các test case
            for idx, (inp, out) in enumerate(test_pairs, 1):
                with open(inp, 'r') as fin, open(out, 'r') as fout:
                    input_data = fin.read()
                    expected_out = clean_output(fout.read())

                start_time = time.perf_counter()
                try:
                    process = subprocess.run(
                        [str(exe_path)], input=input_data, capture_output=True, text=True, timeout=t_limit
                    )
                    exec_time = time.perf_counter() - start_time
                    
                    if process.returncode != 0:
                        status = "RTE"
                    else:
                        student_out = clean_output(process.stdout)
                        status = "AC" if student_out == expected_out else "WA"
                
                except subprocess.TimeoutExpired:
                    exec_time = t_limit
                    status = "TLE"
                except Exception:
                    exec_time = 0.0
                    status = "ERR"

                total_time += exec_time
                details.append(f"T{idx}:{status}")
                if status == "AC": correct_count += 1

            # Xóa file exe rác
            if exe_path.exists():
                os.remove(exe_path)

            score = round((correct_count / total_tests) * 100, 2)
            results_data.append({
                "name": student_name,
                "score": score,
                "time": round(total_time, 3),
                "details": " | ".join(details)
            })

        # Sắp xếp và cập nhật lên UI
        sorted_results = sorted(results_data, key=lambda x: (-x["score"], x["time"]))
        
        # Cập nhật giao diện an toàn qua main thread
        self.root.after(0, self.update_table, sorted_results)
        self.root.after(0, self.export_csv, sorted_results)

    def update_table(self, sorted_results):
        for item in sorted_results:
            self.tree.insert("", "end", values=(item["name"], item["score"], item["time"], item["details"]))
        self.update_status("Hoàn tất chấm điểm!")
        self.btn_judge.config(state="normal")
        messagebox.showinfo("Thành công", "Đã hoàn tất chấm điểm và xuất file CSV!")

    def export_csv(self, sorted_results):
        try:
            with open("bang_diem_clb_gui.csv", mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Thí sinh", "Điểm", "Tổng thời gian (s)", "Chi tiết"])
                for r in sorted_results:
                    writer.writerow([r["name"], r["score"], r["time"], r["details"]])
        except Exception as e:
            print("Lỗi ghi file:", e)

if __name__ == "__main__":
    root = tk.Tk()
    app = AutoJudgeApp(root)
    root.mainloop()