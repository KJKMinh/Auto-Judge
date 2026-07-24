import os
import subprocess
import time
import csv
import sys
from pathlib import Path

# ================= CẤU HÌNH HỆ THỐNG =================
SUBMISSIONS_DIR = "submissions"
TESTCASES_DIR = "testcases"
OUTPUT_REPORT = "bang_diem_clb.csv"
TIME_LIMIT = 1.0 # Giới hạn thời gian (giây) cho mỗi test case
# =====================================================

def get_platform_exe_extension():
    """Trả về đuôi file thực thi tùy theo hệ điều hành (Windows là .exe, Linux/Mac là rỗng)"""
    return ".exe" if sys.platform.startswith("win") else ""

def clean_output(text):
    """
    Chuẩn hóa chuỗi output: 
    Xóa khoảng trắng thừa ở cuối mỗi dòng và bỏ các dòng trống ở cuối file.
    Giúp tránh trường hợp thí sinh in dư dấu cách mà bị chấm sai (WA).
    """
    lines = text.replace('\r\n', '\n').split('\n')
    cleaned_lines = [line.rstrip() for line in lines]
    while cleaned_lines and cleaned_lines[-1] == "":
        cleaned_lines.pop()
    return "\n".join(cleaned_lines)

def compile_cpp(source_file, output_exe):
    """Gọi g++ để biên dịch file C++. Trả về True nếu thành công, False nếu Compile Error (CE)"""
    compile_cmd = ["g++", "-O2", str(source_file), "-o", str(output_exe)]
    try:
        result = subprocess.run(compile_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[CE] Lỗi biên dịch file: {source_file.name}")
            return False
        return True
    except Exception as e:
        print(f"Không tìm thấy trình biên dịch g++. Hãy đảm bảo g++ đã được thêm vào PATH. Lỗi: {e}")
        return False

def run_testcase(exe_path, input_file, expected_output_file):
    """Chạy file thực thi với input, đo thời gian và so sánh với output chuẩn."""
    with open(input_file, 'r') as fin, open(expected_output_file, 'r') as fout:
        input_data = fin.read()
        expected_out = clean_output(fout.read())

    start_time = time.perf_counter()
    
    try:
        # Chạy file thực thi, nạp input và đặt timeout
        process = subprocess.run(
            [str(exe_path)],
            input=input_data,
            capture_output=True,
            text=True,
            timeout=TIME_LIMIT
        )
        exec_time = time.perf_counter() - start_time

        # Bắt lỗi Runtime Error (RTE)
        if process.returncode != 0:
            return "RTE", exec_time
        
        # So sánh output
        student_out = clean_output(process.stdout)
        if student_out == expected_out:
            return "AC", exec_time  # Accepted
        else:
            return "WA", exec_time  # Wrong Answer

    except subprocess.TimeoutExpired:
        return "TLE", TIME_LIMIT # Time Limit Exceeded
    except Exception as e:
        return "ERR", 0.0

def main():
    print("🚀 KHỞI ĐỘNG HỆ THỐNG CHẤM BÀI TỰ ĐỘNG...")
    
    submissions_path = Path(SUBMISSIONS_DIR)
    testcases_path = Path(TESTCASES_DIR)
    
    # Kiểm tra thư mục
    if not submissions_path.exists() or not testcases_path.exists():
        print("❌ Lỗi: Không tìm thấy thư mục 'submissions' hoặc 'testcases'.")
        return

    # Lấy danh sách test case (ghép cặp .in và .out)
    inputs = sorted(list(testcases_path.glob("*.in")))
    test_pairs = []
    for inp in inputs:
        out_file = inp.with_suffix('.out')
        if out_file.exists():
            test_pairs.append((inp, out_file))
    
    total_tests = len(test_pairs)
    if total_tests == 0:
        print("❌ Lỗi: Không tìm thấy bộ test case (.in và .out) nào.")
        return
        
    print(f"📦 Đã tải {total_tests} test cases. Thời gian giới hạn: {TIME_LIMIT}s\n")
    print("-" * 50)

    results_data = []

    # Quét qua từng bài nộp
    for source_file in submissions_path.glob("*.cpp"):
        student_name = source_file.stem
        print(f"▶️ Đang chấm bài: {student_name}")
        
        exe_path = source_file.with_name(student_name + get_platform_exe_extension())
        
        # 1. Biên dịch
        if not compile_cpp(source_file, exe_path):
            results_data.append({
                "Thí sinh": student_name,
                "Điểm": 0,
                "Tổng thời gian (s)": 0,
                "Chi tiết": "CE (Compile Error)"
            })
            continue

        # 2. Chạy qua các test case
        correct_count = 0
        total_time = 0.0
        details = []

        for idx, (inp, out) in enumerate(test_pairs, 1):
            status, exec_time = run_testcase(exe_path, inp, out)
            total_time += exec_time
            details.append(f"T{idx}:{status}")
            
            if status == "AC":
                correct_count += 1
                
        # 3. Tính điểm
        score = round((correct_count / total_tests) * 100, 2)
        status_string = " | ".join(details)
        
        print(f"   => Điểm: {score}/100 | Thời gian: {total_time:.3f}s | Chi tiết: {status_string}")
        
        results_data.append({
            "Thí sinh": student_name,
            "Điểm": score,
            "Tổng thời gian (s)": round(total_time, 3),
            "Chi tiết": status_string
        })

        # Xóa file thực thi sau khi chấm xong để dọn dẹp không gian
        if exe_path.exists():
            os.remove(exe_path)

    # Xuất báo cáo ra file CSV
    print("-" * 50)
    print("📊 Đang tổng hợp kết quả...")
    
    with open(OUTPUT_REPORT, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=["Thí sinh", "Điểm", "Tổng thời gian (s)", "Chi tiết"])
        writer.writeheader()
        # Sắp xếp theo điểm giảm dần, sau đó thời gian chạy tăng dần (tối ưu hơn)
        sorted_results = sorted(results_data, key=lambda x: (-x["Điểm"], x["Tổng thời gian (s)"]))
        writer.writerows(sorted_results)

    print(f"✅ Đã xuất bảng điểm chi tiết ra file: {OUTPUT_REPORT}")

if __name__ == "__main__":
    main()