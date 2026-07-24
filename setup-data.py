import os

def create_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')

print("⏳ Đang khởi tạo dữ liệu mẫu...")

# 1. Tạo thư mục
os.makedirs("testcases", exist_ok=True)
os.makedirs("submissions", exist_ok=True)

# 2. Tạo 3 Test cases (A + B)
print("-> Đang tạo testcases...")
create_file("testcases/01.in", "5 7")
create_file("testcases/01.out", "12")

create_file("testcases/02.in", "100 250")
create_file("testcases/02.out", "350")

create_file("testcases/03.in", "9999 1")
create_file("testcases/03.out", "10000")

# 3. Tạo các file code nộp bài của thí sinh
print("-> Đang tạo file submissions của các thí sinh...")

# Bài chuẩn: AC
giahuy_code = """
#include <iostream>
using namespace std;
int main() {
    long long a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}
"""
create_file("submissions/GiaHuy.cpp", giahuy_code)

# Bài sai logic (tính nhân thay vì cộng): WA
hoangnam_code = """
#include <iostream>
using namespace std;
int main() {
    long long a, b;
    cin >> a >> b;
    cout << a * b << endl; 
    return 0;
}
"""
create_file("submissions/HoangNam.cpp", hoangnam_code)

# Bài lặp vô hạn: TLE
tramanh_code = """
#include <iostream>
using namespace std;
int main() {
    long long a, b;
    cin >> a >> b;
    while(true) {
        // Vòng lặp vô hạn gây lỗi TLE
    }
    cout << a + b << endl;
    return 0;
}
"""
create_file("submissions/TramAnh.cpp", tramanh_code)

# Bài lỗi cú pháp (thiếu ;): CE
trungcuong_code = """
#include <iostream>
using namespace std
int main() {
    long long a, b;
    cin >> a >> b;
    cout << a + b << endl
    return 0;
}
"""
create_file("submissions/TrungCuong.cpp", trungcuong_code)

print("✅ Đã tạo xong thư mục 'testcases' và 'submissions' cùng các file tương ứng!")