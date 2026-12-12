// Trạm chuyển thư cho Pomoruby – dán vào script.google.com, triển khai dạng Ứng dụng web.
// SECRET phải giống hệt biến MAIL_RELAY_SECRET trên máy chủ.
const SECRET = 'DOI-THANH-CHUOI-BI-MAT-CUA-BAN';

function doPost(e) {
  const d = JSON.parse(e.postData.contents);
  if (d.secret !== SECRET) return ContentService.createTextOutput('forbidden');
  MailApp.sendEmail({ to: d.to, subject: d.subject, htmlBody: d.html, name: 'Pomoruby' });
  return ContentService.createTextOutput('ok');
}
