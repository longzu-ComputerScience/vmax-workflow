# Vu Workflow

Skill tái sử dụng cho AI coding agent, giúp nghiên cứu, phát triển và kiểm chứng công việc dựa trên bằng chứng, mà không biến mọi nhiệm vụ thành một quy trình nghiên cứu dài dòng.

Được thiết kế cho Codex và Claude Code. Skill cũng có thể được import vào ChatGPT nếu workspace hỗ trợ. Ban đầu, Skill được xây dựng từ quy trình phát triển phần mềm và nghiên cứu AI ứng dụng của tôi, sau đó tổng quát hóa để người dùng khác có thể áp dụng.

## Cài đặt bằng AI coding agent

Mở Codex hoặc Claude Code, gửi prompt sau và cho phép agent thực hiện các thao tác cài đặt cần thiết:

```text
Install Vu Workflow from https://github.com/longzu-ComputerScience/vu-workflow for both Codex and Claude Code at user scope.

Read the README and review the installer before execution. Set up the shared canonical skill, global instructions, and learning mechanism. Preserve existing configurations and skills. Verify all paths and links after installation, and report any conflicts or failures.
```

Agent cần có quyền truy cập Internet, terminal và các thư mục cấu hình cấp người dùng. Nếu chỉ sử dụng một coding agent, có thể cài đặt thủ công theo hướng dẫn bên dưới.

## Cài đặt bằng terminal

Yêu cầu: Git, Python 3.10 trở lên và coding agent bạn đang sử dụng. Không cần cài thêm Python package hoặc agent CLI. Đọc nội dung Skill và installer trước khi chạy.

```sh
git clone https://github.com/longzu-ComputerScience/vu-workflow.git
cd vu-workflow
python vu-workflow/scripts/install.py
```

Thay `python` bằng `python3` nếu đó là lệnh Python trên máy bạn.

Script tự động thiết lập:

| Đường dẫn | Chức năng |
| --- | --- |
| `~/.agents/skills/vu-workflow/` | Bản Skill gốc dùng chung |
| `~/.codex/AGENTS.md` | Bổ sung hướng dẫn cấp người dùng cho Codex |
| `~/.claude/CLAUDE.md` | Bổ sung hướng dẫn cấp người dùng cho Claude Code |
| `~/.claude/skills/vu-workflow` | Directory junction trên Windows hoặc symbolic link trên macOS/Linux, trỏ đến Skill gốc |
| `~/.vu-agent-workflow/` | Kho quy tắc học được và bản sao lưu cấu hình |

Ký hiệu `~` đại diện cho thư mục người dùng. Script có xét đến thư mục cấu hình Codex và Claude tùy chỉnh qua các biến môi trường tương ứng.

Cấu hình hiện có được giữ nguyên và sao lưu tại `~/.vu-agent-workflow/install-backups/`. Installer từ chối ghi đè nếu phát hiện bản Skill khác hoặc cấu hình xung đột. Một số môi trường có đường dẫn tùy chỉnh hoặc giới hạn quyền truy cập có thể cần thiết lập thủ công.

Nếu chỉ muốn cài Skill mà không chạy installer, sao chép toàn bộ thư mục `vu-workflow/` bên trong repository vào `~/.agents/skills/` cho Codex hoặc `~/.claude/skills/` cho Claude Code. Nếu sử dụng cả hai agent trên cùng một máy, nên dùng installer để chỉ duy trì một bản Skill gốc. Nếu chỉ áp dụng cho một dự án, đặt Skill vào thư mục skills cấp dự án tương ứng và lưu các ràng buộc riêng trong file hướng dẫn của repository.

## Vu Workflow hoạt động như thế nào?

| Chế độ | Nhiệm vụ phù hợp | Quy trình |
| --- | --- | --- |
| Quick | Sửa nhỏ, giải thích trực tiếp | Đọc context cần thiết và kiểm tra có trọng tâm |
| Standard | Phát triển tính năng, sửa bug, code review | Kiểm tra trạng thái, chẩn đoán, triển khai và kiểm chứng |
| Deep | Nghiên cứu, kiến trúc, ML experiment, thay đổi có rủi ro cao | Khôi phục bằng chứng trước đó, thiết lập baseline, đánh giá trade-off, kiểm chứng theo giai đoạn và đảm bảo khả năng tái lập |

Skill yêu cầu agent phản biện các đề xuất chưa được kiểm chứng, nghiên cứu có chọn lọc, tránh thay đổi ngoài phạm vi và phân biệt kết quả local, validation với kết quả chính thức. Agent không được tuyên bố thành công khi thiếu bằng chứng. Các quy định và quyền hạn riêng của từng dự án vẫn được giữ nguyên.

## Sử dụng

Mở session mới sau khi cài đặt. Giao nhiệm vụ như bình thường để agent tự nhận diện Skill khi phù hợp. Bạn cũng có thể gọi trực tiếp:

- Codex: `$vu-workflow` kèm nhiệm vụ.
- Claude Code: `/vu-workflow` kèm nhiệm vụ.

Ví dụ:

```text
Fix the checkout bug without changing unrelated behavior. Verify the actual flow.
```

```text
Investigate whether an alternative classifier can improve validation performance.
Compare against the current baseline, then implement only a justified improvement.
```

Để kiểm tra agent đã nhận diện đúng Skill sau khi cài đặt, gửi prompt:

```text
Identify vu-workflow and its global instructions. Explain how you would apply it to a simple task versus a complex task. Do not modify anything.
```

## Sử dụng trên ChatGPT

Tạo file ZIP chỉ chứa các file Skill được Git quản lý trong repository:

```sh
git archive --format=zip --output=skill.zip HEAD vu-workflow
```

Trong workspace ChatGPT có hỗ trợ Skills, vào Plugins > Skills > Add > Upload from your computer và chọn `skill.zip`. Kiểm tra nội dung và kết quả quét nếu có.

Khả năng sử dụng Skills phụ thuộc vào cấu hình workspace. Bản Skill trên ChatGPT độc lập với bản cài trên máy; các quy tắc học được từ Codex hoặc Claude Code không tự động đồng bộ lên ChatGPT.

## Cơ chế học có kiểm soát

Script quản lý quy tắc chỉ sử dụng Python standard library. Codex và Claude Code trên cùng một tài khoản hệ điều hành dùng chung kho dữ liệu tại `~/.vu-agent-workflow`.

Agent có thể đề xuất quy tắc có khả năng áp dụng lâu dài, kèm bằng chứng và đánh giá so với các quy tắc hiện có. Quy tắc chỉ được kích hoạt theo cơ chế xác nhận đã quy định. Proposal riêng biệt, append-only events, writer lock và revision checking giúp tránh ghi đè khi nhiều agent cập nhật đồng thời.

Từ thư mục repository đã clone (hoặc sử dụng đường dẫn script đã cài):

```sh
python vu-workflow/scripts/learn.py list
python vu-workflow/scripts/learn.py pending
python vu-workflow/scripts/learn.py list --topic verification
```

Xem [quy trình học và cập nhật quy tắc](vu-workflow/references/learning.md) để biết cấu trúc proposal, cách kích hoạt và thu hồi quy tắc.

Các bài học được lưu local. Không commit lịch sử cá nhân, nội dung chat, secrets hoặc quyền hạn riêng của dự án. Đây là cơ chế phối hợp giữa các agent, không phải security boundary và không tự xác minh được tính đúng đắn về mặt ngữ nghĩa. Agent vẫn phải độc lập kiểm tra bằng chứng và xung đột trước khi cập nhật.

## Cấu trúc và kiểm thử

- [SKILL.md](vu-workflow/SKILL.md): entrypoint và các nguyên tắc làm việc.
- [references/](vu-workflow/references): nghiên cứu, tiêu chuẩn chất lượng, ràng buộc dự án và cơ chế học.
- [scripts/](vu-workflow/scripts): installer, kho quy tắc và bộ kiểm thử.
- [agents/openai.yaml](vu-workflow/agents/openai.yaml): metadata của Skill.

Chạy bộ kiểm thử độc lập cho cơ chế học:

```sh
python -B -m unittest discover -s vu-workflow/scripts -p test_learn.py -v
```

Các test kiểm tra proposal đồng thời, writer lock, revision cũ, quy tắc trùng lặp, xác nhận, phạm vi và audit history bằng kho dữ liệu tạm. Kết quả kiểm thử không chứng minh rằng mọi model luôn tuân thủ hướng dẫn hoặc Skill cải thiện mọi nhiệm vụ.

## Cập nhật và gỡ cài đặt

Kiểm tra diff trước khi pull các thay đổi từ GitHub. Bản Skill đã cài độc lập với bản repository được clone. Hiện chưa có script cập nhật tự động; installer chủ động từ chối thay thế một bản Skill khác đang tồn tại. Cần đối chiếu các quy tắc local, tạo backup có phiên bản và xử lý xung đột trước khi cập nhật thư mục gốc. Không ghi đè các bài học đã lưu hoặc chỉnh sửa đồng thời hai bản Skill.

Để gỡ cài đặt, đóng các session agent, xóa riêng khối hướng dẫn `vu-workflow` có marker trong hai file cấu hình cấp người dùng, sau đó xóa directory junction hoặc symbolic link của Claude Code (không xóa qua liên kết đến thư mục gốc). Chỉ xóa bản Skill gốc nếu không còn sử dụng. Giữ lại kho quy tắc học được và backup trừ khi bạn muốn xóa chúng.

## Tài liệu tham khảo

- [Codex skills](https://developers.openai.com/codex/skills/)
- [Codex global instructions](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

Repository được công khai nhưng hiện chưa có giấy phép mã nguồn mở (LICENSE) cụ thể.
