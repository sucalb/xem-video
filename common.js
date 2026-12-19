// Chuẩn hoá họ tên giống hệt capnhat.py: bỏ khoảng trắng thừa, chữ thường, giữ dấu tiếng Việt.
function normalizeName(s) {
  return String(s || '').normalize('NFC').trim().replace(/\s+/g, ' ').toLowerCase();
}

// Băm SHA-256 (muối + tên) để danh sách trên web không lộ họ tên thật.
async function hashName(name) {
  const data = new TextEncoder().encode(APP_DATA.salt + normalizeName(name));
  const buf = await crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

// "Thứ Bảy, ngày 19 tháng 12 năm 2026" — như giáo viên ghi đầu bảng
function todayVi() {
  const d = new Date();
  const thu = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'][d.getDay()];
  return `${thu}, ngày ${d.getDate()} tháng ${d.getMonth() + 1} năm ${d.getFullYear()}`;
}
