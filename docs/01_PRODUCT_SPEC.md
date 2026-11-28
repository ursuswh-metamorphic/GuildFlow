# 01 — Product specification | GuildFlow v1.0
**Baseline:** 29/11/2026 · Aevum MVP · Proposed specification, not implemented.

## Vision & positioning
GuildFlow — The trust infrastructure for independent teams. **Build together. Prove your work. Get paid fairly.**

Workspace cho nhóm freelance độc lập: cùng thương lượng, ghi nhận đóng góp có thể đối soát, bảo vệ phần thu nhập đã cam kết và giải ngân bằng stablecoin. Không phải marketplace, DAO tổng quát hay dịch vụ pháp lý. Blockchain là lớp thực thi và kiểm chứng, không phải UX trung tâm.

## Problem / solution
| Problem | Trước | Sau (mục tiêu) |
|---|---|---|
| Trust | Khách chuyển toàn bộ tiền cho leader; thành viên phụ thuộc leader | Escrow theo milestone; từng thành viên nhận trực tiếp |
| Contribution | GitHub/chat/file rời rạc; tự thu thập khi tranh chấp | Evidence timeline theo task và người; hash, provenance, acceptance |
| Coordination | Scope, phí, deadline thay đổi qua chat | Proposal, xác nhận, versioned agreement |
| Dispute | Một người giữ tiền và thông tin | Freeze từng phần, hồ sơ chứng cứ, quy tắc phân xử đã ký |

**USP hypothesis:** Evidence-backed collaborative settlement: nối Agreement → Task → Evidence → Acceptance → Settlement. AI hỗ trợ diễn giải; người có thẩm quyền ký; contract thực thi. Không tuyên bố độc quyền.

## Target audience / personas (hypotheses)
Beachhead: nhóm 2–5 freelancer software/AI/design, làm dự án quốc tế khoảng 1–10k USD, có GitHub và sẵn sàng thử stablecoin. Không ép nhóm đã có công cụ tốt di chuyển chat.
- Contributor: muốn biết phần thu nhập, bằng chứng và tiến độ giải ngân; sợ bị phủ nhận công sức.
- Team lead: người tạo dự án, quản lý scope; có thể là người mua. Cần uy tín, giảm công việc chia tiền; không được kiểm soát đơn phương tiền chung.
- Client: người trả tiền, nghiệm thu; cần điều kiện rõ, không cần học blockchain phức tạp.
- Neutral resolver: người được chỉ định trước, chỉ có quyền với tranche tranh chấp.

Journey: discover → create/join guild → draft project → sign → fund → work/evidence → negotiate scope → submit → accept/dispute → claim → return/refer. Aha moments: thấy phần tiền được bảo vệ; bằng chứng xác minh được; nhận payout trực tiếp.

## Market & competition
World Bank Working Without Borders (2023) ước tính 154–435 triệu người làm online gig work; đây là bối cảnh TAM, không phải số khách hàng GuildFlow. SAM: nhóm freelance cộng tác ở thị trường có hạ tầng thanh toán phù hợp. SOM: nhóm kỹ thuật 2–5 người crypto-compatible; chưa đủ dữ liệu định lượng. Nguồn nền: https://www.worldbank.org/en/publication/working-without-borders

| Reference | Năng lực đáng nghiên cứu | Câu hỏi khác biệt |
|---|---|---|
| Upwork | Milestones, payment protection, dispute, agency contracts | Payout từng contributor trong nhóm mang khách riêng? |
| Request Finance | Stablecoin invoicing, payment operations | Evidence gắn với nghĩa vụ và thay đổi scope? |
| Safe | Multisig, treasury governance | UX nghiệp vụ milestone và nghiệm thu? |
| Kleros | Escrow/arbitration, evidence | Thu thập chứng cứ liên tục trước dispute? |
| Coordinape (historical reference) | Contributor compensation | Trả tiền dựa trên cam kết khách hàng, không chỉ đánh giá ngang hàng? |

Research starting points: https://support.upwork.com/ · https://www.request.finance/ · https://safe.global/ · https://kleros.io/ · https://coordinape.com/. Không xem bảng là feature audit cập nhật hay tuyên bố đối thủ không có tính năng. Re-verify trước khi pitch.

Qualitative discovery từ thảo luận trước: chia 50/50 khi một người không hoàn thành (https://www.reddit.com/r/AmItheAsshole/comments/hrurhh/); subcontractor chậm trả (https://www.reddit.com/r/freelance/comments/k00hdq/); trách nhiệm thanh toán mơ hồ (https://www.reddit.com/r/freelance/comments/ixufvx/). Đây là lead để xác minh lại, lời kể một phía, không phải số liệu prevalence hay bằng chứng willingness-to-pay.

## Business hypotheses
Free workspace + evidence cơ bản; thử 0.75% phí settlement hoặc $15/team/month Pro. MVP **không thu phí**, không mainnet, không nhận tiền thật. Kiểm chứng khả năng khách chịu ký quỹ và tổng chi phí on/off-ramp. Phỏng vấn 10–15 contributors, 5 leads, 5 clients; thử 5–10 nhóm. Metrics: signed-project activation, funded milestone rate, paid milestones, repeat-project rate, dispute time/cost, willingness to pay. Không fake traction.

## Principles
Evidence by default; agreement before execution; no single person controls everyone’s earnings. Hash không chứng minh chất lượng hay sự thật; arbitration vẫn có trust assumption. Không đưa nội dung khách hàng lên public chain. Xem 02 cho scope, 05–07 cho normative rules.
