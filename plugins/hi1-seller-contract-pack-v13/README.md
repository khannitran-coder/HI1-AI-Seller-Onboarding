# hi1-seller-contract-pack

Lập bộ hợp đồng hợp tác Hi1 cho một nhà bán: hợp đồng chính, phụ lục Affiliate, bảng giá Excel, gộp thành 1 file PDF. Từ bản 1.2.0, mọi dữ liệu đầu vào được đọc từ **Google Drive công ty**, còn bản cuối được tải lên lại Drive. Máy chỉ dùng để xử lý tạm, nên máy nào có connector cũng chạy được.

## 1. Bật connector

Trong Claude, phần Settings → Connectors, bật:

- **Google Drive**: dùng search_files, get_file_metadata, download_file_content, create_file, trash_file.
- **Google Sheets**: dùng get_values.

Tài khoản Google gắn với connector phải **được chia sẻ** thư mục NHÀ BÁN, thư mục đối soát và thư mục mẫu. Cần quyền chỉnh sửa ở thư mục NHÀ BÁN để tải bản cuối lên.

Máy cần có Python (gồm python-docx, openpyxl, pypdf, pdfplumber hoặc PyMuPDF) và LibreOffice hoặc Microsoft Office.

## 2. Điền `skills/hi1-seller-contract-pack/config/drive.json`

ID thư mục là đoạn đứng sau `/folders/` trong link Drive.

| Khóa | Ý nghĩa | Bắt buộc |
|---|---|---|
| `nha_ban_root` | Thư mục gốc NHÀ BÁN. Mỗi nhà bán có một thư mục con | Có |
| `ten_thu_muc_hop_dong` | Tên thư mục con chứa hợp đồng, mặc định `HỢP ĐỒNG` | Có (đã điền sẵn) |
| `doi_soat_folder` | Thư mục file đối soát. Để `null` thì bỏ qua bước đối soát, nhưng báo cáo sẽ ghi "chưa đối soát" | Nên có |
| `doi_soat_muc_dich` | Mô tả mục đích đối soát | Không |
| `mau_folder`, `mau_hop_dong_ten`, `mau_affiliate_ten`, `mau_bang_gia_ten` | Thư mục và tên các tệp trong bộ mẫu mới 26/12/2026 | Có (đã điền sẵn) |
| `mau_vtp_uyquyen_folder` | Thư mục chứa VTP.pdf, Ủy quyền KTA scan.pdf | Có (đã điền sẵn) |
| `kho_tri_thuc` | Nơi lưu `hop-dong.md`, `don-hang-thanh-toan.md`, `affiliate.md`: `"project"`, hoặc `"drive"` kèm `folder` | Có |
| `tmp_toi_thieu_gb` | Dung lượng trống tối thiểu trên ổ chứa thư mục tạm, mặc định 1 | Có |

Khóa nào bắt buộc mà còn `null`, skill sẽ dừng và báo đúng tên khóa đó.

Ổ chứa thư mục tạm còn chưa tới 1 GB thì đặt biến môi trường `CLAUDE_CODE_TMPDIR` sang ổ khác, ví dụ:

```powershell
setx CLAUDE_CODE_TMPDIR "<đường dẫn thư mục tạm trên ổ khác>"
```

Sau đó mở lại Claude.

## 3. Chạy thử

1. **Nhà bán đã có HỢP ĐỒNG**: "làm lại hợp đồng cho <tên nhà bán>". Kết quả mong đợi: PDF gộp được gửi trong chat, các file `(bản cuối)` nằm trong thư mục `HỢP ĐỒNG` trên Drive, và phần "Nguồn" có fileId kèm modifiedTime.
2. **Nhà bán mới**, chưa có thư mục HỢP ĐỒNG: dán thông tin Bên B rồi yêu cầu làm hợp đồng. Kết quả mong đợi: skill dùng bộ mẫu mới trên Drive, tạo thư mục `HỢP ĐỒNG` rồi tải bản cuối lên đó.
3. **Thiếu connector**: tắt connector Google Drive rồi chạy. Kết quả mong đợi: skill dừng ngay ở Bước 0 và nói rõ cần bật connector nào.

Không có Drive mà vẫn cần chạy thì dán đường dẫn thư mục NHÀ BÁN trên máy vào chat. Skill sẽ chạy chế độ local dự phòng.

## Lưu ý

- Skill không ghi đè file cũ trên Drive. Đã có file trùng tên thì file mới được thêm hậu tố ngày, bản cũ để người dùng tự xoá.
- Skill không đổi quyền chia sẻ của file hay thư mục nào.
- Từ bản 1.4.0, plugin dùng bộ mẫu 26/12/2026; mẫu 11.11.2026 đã bị gỡ. Các tệp trong `mau/` là bản dự phòng khi không đọc được Drive. Giấy ủy quyền chỉ lấy từ Drive.
