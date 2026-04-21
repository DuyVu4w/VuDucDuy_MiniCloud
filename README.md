# THÔNG TIN SINH VIÊN
Họ Tên: Vũ Đức Duy
MSSV: 42200428
Đại Học Tôn Đức Thắng

# ĐỀ TÀI
Xây dựng hệ thống MiniCloud mô phỏng các hệ thống lớn với các nguyên lí cơ bản

# CHI TIẾT TESTING

### Quản lý Container:
- Xóa tất cả container đang chạy (PowerShell): 
  ```powershell
  docker ps -aq | ForEach-Object { docker rm -f $_ }
  ```
- Xem tất cả container:
  ```bash
  docker ps -a
  ```
- Build và khởi chạy tất cả services:
  ```bash
  docker compose build --no-cache
  docker compose up -d
  ```

---

## 1. Kiểm tra API Gateway/Proxy & Load Balancing (Round Robin)
Hệ thống sử dụng **Nginx** (`api-gateway-proxy-server`) chạy trên cổng `80`, làm Proxy chính và thực hiện **Load Balancing** giữa 2 frontend server (`web-frontend-server` và `web-frontend-server-2`) bằng **thuật toán Round Robin mặc định** của Nginx.
- Web Frontend: [http://localhost](http://localhost)
- Để kiểm tra cân bằng tải Round Robin, nếu reload trang liên tục hoặc chạy lệnh curl nhiều lần, request sẽ được luân phiên xử lý bởi 2 web containers:
  ```bash
  curl -I http://localhost
  ```

## 2. Kiểm tra server Backend
Backend chạy trên cổng `8085` ngoài host, và cũng được map trên API Gateway ở endpoint `/api/` hoặc `/student/`.
- Kiểm tra trực tiếp: [http://localhost:8085](http://localhost:8085)
- Kiểm tra qua Proxy: [http://localhost/api/](http://localhost/api/)

## 3. Kiểm tra dữ liệu trong Database (MariaDB)
Chạy trực tiếp vào container đang chạy:
```bash
docker exec -it relational-database-server mariadb -u root -p"${SQL_PASSWORD}" -e "USE minicloud; SHOW TABLES; SELECT * FROM notes;"
```
Khởi tạo 1 container tạm thời mới để kết nối trong mạng ảo:
```bash
docker run -it --rm --network cloud-net mariadb:11 bash -c "mariadb -h relational-database-server -u root -p'${SQL_PASSWORD}' -e 'USE minicloud; SHOW TABLES; SELECT * FROM notes;'"
```

## 4. Kiểm tra dữ liệu trong Object Storage (MinIO)
MinIO chạy trên localhost cung cấp S3-compatible endpoints.
- Trình duyệt quản lý (Console): [http://localhost:9001](http://localhost:9001)
- Endpoint MinIO API: `localhost:9000`
- Account mặc định: `minioadmin` / `minioadmin`

## 5. Kiểm tra Auth server (Keycloak)
Hệ thống Keycloak giúp quản lý identity.
- Keycloak Admin Console: [http://localhost:8081/auth/](http://localhost:8081/auth/) hoặc thông qua Nginx: [http://localhost/auth/](http://localhost/auth/)
- Đăng nhập với tài khoản Admin: `admin` / `admin`

## 6. Kiểm tra Internal DNS (BIND9)
Kiểm tra phân giải từ bên trong mạng `cloud-net`:
```bash
docker exec -it internal-dns-server dig "@127.0.0.1" web-frontend-server.cloud.local +short
```
Kiểm tra từ máy thật qua port expose `1053`:
```powershell
nslookup -port=1053 web-frontend-server.cloud.local 127.0.0.1
```

## 7. Kiểm tra Monitor Prometheus
Prometheus pull resource logs và metrics từ node_exporter và các server khác.
- Giao diện Prometheus: [http://localhost:9090](http://localhost:9090)

## 8. Kiểm tra Monitor Grafana
Grafana đọc dữ liệu từ Prometheus để visual hóa biểu đồ monitor hệ thống.
- Giao diện Grafana: [http://localhost:3000](http://localhost:3000)
- Thông tin đăng nhập mặc định: `admin` / `admin` (sẽ được prompt để change my pasword lần đầu).