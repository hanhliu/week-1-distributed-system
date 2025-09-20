import socket
import time


# Hàm gửi request và nhận response
def send_request(host='localhost', port=8080, request_lines=None):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.connect((host, port))
            # Gửi request
            request = '\n'.join(request_lines) + '\n'
            sock.send(request.encode('utf-8'))
            # Nhận response
            response = sock.recv(4096).decode('utf-8').strip()
            return response
        except Exception as e:
            return f"Error: {str(e)}"


# Danh sách ca kiểm thử
test_cases = [
    {
        "name": "Hợp lệ: SET key value",
        "request": ["1.0", "SET testkey testvalue"],
        "expected": "200 OK",
        "type": "Hợp lệ"
    },
    {
        "name": "Hợp lệ: GET key tồn tại",
        "request": ["1.0", "GET testkey"],
        "expected": "200 OK\ntestvalue",
        "type": "Hợp lệ"
    },
    {
        "name": "Hợp lệ: DEL key tồn tại",
        "request": ["1.0", "DEL testkey"],
        "expected": "200 OK",
        "type": "Hợp lệ"
    },
    {
        "name": "Hợp lệ: DEL key không tồn tại (idempotent)",
        "request": ["1.0", "DEL nonexist"],
        "expected": "404 NOT_FOUND",
        "type": "Hợp lệ"
    },
    {
        "name": "Hợp lệ: STATS",
        "request": ["1.0", "STATS"],
        "expected": "200 OK\n0",
        "type": "Hợp lệ"
    },
    {
        "name": "Lỗi: Thiếu version",
        "request": ["SET key value"],
        "expected": "400 BAD_REQUEST",
        "type": "Lỗi"
    },
    {
        "name": "Lỗi: Thiếu value cho SET",
        "request": ["1.0", "SET key"],
        "expected": "400 BAD_REQUEST Invalid SET format, missing value",
        "type": "Lỗi"
    },
    {
        "name": "Lỗi: Command không tồn tại",
        "request": ["1.0", "UNKNOWN cmd"],
        "expected": "400 BAD_REQUEST Unknown command",
        "type": "Lỗi"
    },
    {
        "name": "Lỗi: GET key không tồn tại",
        "request": ["1.0", "GET nonexist"],
        "expected": "404 NOT_FOUND",
        "type": "Lỗi"
    }
]


def run_tests(host='localhost', port=8080):
    print("Bắt đầu chạy kiểm thử...")
    passed = 0
    total = len(test_cases)

    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['name']} ({test['type']})")
        print(f"Request: {test['request']}")

        # Gửi request và nhận response
        response = send_request(host, port, test['request'])

        # So sánh với expected
        if response == test['expected']:
            print(f"PASS: Nhận được response đúng: {response}")
            passed += 1
        else:
            print(f"FAIL: Mong đợi: {test['expected']}, Nhận được: {response}")

        # Nghỉ ngắn giữa các test để tránh overload server
        time.sleep(0.1)

    print(f"\nKết quả: {passed}/{total} test passed.")


if __name__ == "__main__":
    host = 'localhost'
    port = 8080
    run_tests(host, port)