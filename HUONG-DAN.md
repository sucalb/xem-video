# Web xem video có kiểm tra họ tên (GitHub Pages)

## Các thư mục
| Mục | Đưa lên GitHub? | Ý nghĩa |
|---|---|---|
| `video-goc/` | ❌ Không | Bỏ video gốc (.mov, .mp4) vào đây. Tên file = tên hiển thị trên web. |
| `students.txt` | ❌ Không | Mỗi dòng một họ tên được phép xem. Không phân biệt hoa/thường, phải đúng dấu. |
| `videos/` | ✅ Có | Video đã được cắt thành các phần < 90MB (tự sinh). |
| `data.js` | ✅ Có | Danh sách tên đã mã hoá + danh sách video (tự sinh). |
| `index.html`, `watch.html`, `style.css`, `common.js` | ✅ Có | Trang web. |

## Lần đầu đưa lên GitHub
1. Tạo kho **Public** mới trên github.com (ví dụ tên `xem-video`), không tích tạo README.
2. Trong thư mục này chạy:

       git add -A
       git commit -m "Trang xem video"
       git remote add origin https://github.com/<tên-tài-khoản>/xem-video.git
       git push -u origin main

3. Trên GitHub: **Settings → Pages → Branch: `main` / `(root)` → Save**.
   Sau 1–2 phút link sẽ là `https://<tên-tài-khoản>.github.io/xem-video/` — gửi link này cho học viên.

## Mỗi lần thêm video hoặc sửa danh sách học viên
1. Bỏ video vào `video-goc/` và/hoặc sửa `students.txt`.
2. Chạy:

       python3 capnhat.py
       git add -A
       git commit -m "Cập nhật"
       git push

Khoảng 1–2 phút sau trang web tự cập nhật.

## Cơ chế chống rời trang
- Chuyển tab, thu nhỏ trình duyệt, bấm sang ứng dụng khác, khoá màn hình điện thoại
  ⇒ video dừng, về 0:00 (về đầu phần 1), hiện cảnh báo.
- Không tua vượt phần chưa xem, không tăng tốc độ, tắt nút tải xuống / chuột phải / PiP.
- Tên học viên chạy mờ trên video.
- Video dài được cắt thành nhiều phần nhưng phát nối tiếp tự động, học viên thấy như một video.

## Hạn chế (do GitHub Pages không có máy chủ)
- Người rành kỹ thuật có thể mở mã nguồn để bỏ qua bước nhập tên, hoặc lấy trực tiếp link file video.
- Không ghi lại được ai đã xem / ai rời trang.
- Kho phải để Public (tên học viên đã được mã hoá nên không lộ). Giới hạn GitHub Pages: tổng ~1GB, ~100GB băng thông/tháng.
