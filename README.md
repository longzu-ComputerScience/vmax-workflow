# Vmax Workflow

Phiên bản hiện tại: **1.1.1**. Bản Skill gồm cả installer, updater và cơ chế học có kiểm soát.

Skill tái sử dụng cho AI coding agent, giúp nghiên cứu, phát triển và kiểm chứng công việc dựa trên bằng chứng, mà không biến mọi nhiệm vụ thành một quy trình nghiên cứu dài dòng.

Được thiết kế cho Codex và Claude Code. Skill cũng có thể được import vào ChatGPT nếu workspace hỗ trợ. Ban đầu, Skill được xây dựng từ quy trình phát triển phần mềm và nghiên cứu AI ứng dụng của tôi, sau đó tổng quát hóa để người dùng khác có thể áp dụng.

## 1. Cài đặt cho ChatGPT

### 1.1. Cài đặt bằng ChatGPT

Nếu chỉ sử dụng ChatGPT, bạn không cần cài Git, Python, Codex hay Claude Code. Gửi prompt sau trong một cuộc chat có hỗ trợ Skills:

```text
Install Vmax Workflow as a reusable ChatGPT skill from https://github.com/longzu-ComputerScience/vmax-workflow.

Read the README and retrieve the complete inner vmax-workflow directory from the latest commit on main, including SKILL.md and all supporting files. Identify the source commit and version. Preserve the original skill contents; do not recreate missing files from snippets or rewrite its rules. Review the files for safety, validate the skill, and package only that directory as skill.zip.

If your workspace supports skill creation or installation from chat, prepare the skill for installation and present any required review or confirmation. Otherwise, return the validated skill.zip as a downloadable file and explain exactly how to upload it through the Skills page. If you cannot retrieve the complete source, ask me to upload the repository ZIP instead of guessing.

Do not run the local Codex/Claude installer or updater, modify my computer, change Custom Instructions, or claim installation succeeded without confirmation.
```

ChatGPT có thể chuẩn bị Skill ngay trong cuộc chat nếu workspace và công cụ hiện có hỗ trợ. Người dùng vẫn cần kiểm tra nội dung, xác nhận cài đặt và xử lý yêu cầu review nếu có.

### 1.2. Import ZIP thủ công

1. Tải repository từ GitHub bằng **Code > Download ZIP**, sau đó giải nén và nén lại riêng thư mục `vmax-workflow/` bên trong thành `skill.zip`. Không nén toàn bộ repository.
2. Hoặc nếu đã clone repository, chạy lệnh sau từ thư mục gốc của repository:

   ```sh
   git archive --format=zip --output=skill.zip HEAD vmax-workflow
   ```

3. Mở [Skills trong ChatGPT](https://chatgpt.com/skills), hoặc vào Plugins > Skills.
4. Chọn **Create > Upload from your computer**, chọn `skill.zip`, kiểm tra kết quả security scan và xác nhận nếu được yêu cầu.

Xem [hướng dẫn chính thức của OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) nếu giao diện thay đổi hoặc workspace giới hạn quyền sử dụng Skills.

## 2. Cài đặt cho coding agent

### 2.1. Cài đặt bằng AI coding agent

Mở Codex hoặc Claude Code, gửi prompt sau và cho phép agent thực hiện các thao tác cài đặt cần thiết:

```text
Install Vmax Workflow from https://github.com/longzu-ComputerScience/vmax-workflow for both Codex and Claude Code at user scope.

Read the README and review the installer before execution. Set up the shared canonical skill, global instructions, and learning mechanism. Preserve existing configurations and skills. Verify all paths and links after installation, and report any conflicts or failures.
```

Agent cần có quyền truy cập Internet, terminal và các thư mục cấu hình cấp người dùng. Nếu chỉ sử dụng một coding agent, có thể cài đặt thủ công theo hướng dẫn bên dưới.

### 2.2. Cài đặt bằng terminal

Yêu cầu: Git, Python 3.10 trở lên và coding agent bạn đang sử dụng. Không cần cài thêm Python package hoặc agent CLI. Đọc nội dung Skill và installer trước khi chạy.

```sh
git clone https://github.com/longzu-ComputerScience/vmax-workflow.git
cd vmax-workflow
python vmax-workflow/scripts/install.py
```

Thay `python` bằng `python3` nếu đó là lệnh Python trên máy bạn.

Script tự động thiết lập:

| Đường dẫn | Chức năng |
| --- | --- |
| `~/.agents/skills/vmax-workflow/` | Bản Skill gốc dùng chung |
| `~/.codex/AGENTS.md` | Bổ sung hướng dẫn cấp người dùng cho Codex |
| `~/.claude/CLAUDE.md` | Bổ sung hướng dẫn cấp người dùng cho Claude Code |
| `~/.claude/skills/vmax-workflow` | Directory junction trên Windows hoặc symbolic link trên macOS/Linux, trỏ đến Skill gốc |
| `~/.vmax-agent-workflow/` | Kho quy tắc học được và bản sao lưu cấu hình |

Ký hiệu `~` đại diện cho thư mục người dùng. Script có xét đến thư mục cấu hình Codex và Claude tùy chỉnh qua các biến môi trường tương ứng.

Cấu hình hiện có được giữ nguyên và sao lưu tại `~/.vmax-agent-workflow/install-backups/`. Installer từ chối ghi đè nếu phát hiện bản Skill khác hoặc cấu hình xung đột. Một số môi trường có đường dẫn tùy chỉnh hoặc giới hạn quyền truy cập có thể cần thiết lập thủ công.

Nếu chỉ muốn cài Skill mà không chạy installer, sao chép toàn bộ thư mục `vmax-workflow/` bên trong repository vào `~/.agents/skills/` cho Codex hoặc `~/.claude/skills/` cho Claude Code. Nếu sử dụng cả hai agent trên cùng một máy, nên dùng installer để chỉ duy trì một bản Skill gốc. Nếu chỉ áp dụng cho một dự án, đặt Skill vào thư mục skills cấp dự án tương ứng và lưu các ràng buộc riêng trong file hướng dẫn của repository.

## 3. Sử dụng Vmax Workflow

### 3.1. Vmax Workflow hoạt động như thế nào?

| Chế độ | Nhiệm vụ phù hợp | Quy trình |
| --- | --- | --- |
| Quick | Sửa nhỏ, giải thích trực tiếp | Đọc context cần thiết và kiểm tra có trọng tâm |
| Standard | Phát triển tính năng, sửa bug, code review | Kiểm tra trạng thái, chẩn đoán, triển khai và kiểm chứng |
| Deep | Nghiên cứu, kiến trúc, ML experiment, thay đổi có rủi ro cao | Khôi phục bằng chứng trước đó, thiết lập baseline, đánh giá trade-off, kiểm chứng theo giai đoạn và đảm bảo khả năng tái lập |

Skill yêu cầu agent phản biện các đề xuất chưa được kiểm chứng, nghiên cứu có chọn lọc, tránh thay đổi ngoài phạm vi và phân biệt kết quả local, validation với kết quả chính thức. Agent không được tuyên bố thành công khi thiếu bằng chứng. Các quy định và quyền hạn riêng của từng dự án vẫn được giữ nguyên.

### 3.2. Sử dụng và kiểm tra

Mở session mới sau khi cài đặt. Giao nhiệm vụ như bình thường để agent tự nhận diện Skill khi phù hợp. Bạn cũng có thể gọi trực tiếp:

- Codex: `$vmax-workflow` kèm nhiệm vụ.
- Claude Code: `/vmax-workflow` kèm nhiệm vụ.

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
Identify vmax-workflow and its global instructions. Explain how you would apply it to a simple task versus a complex task. Do not modify anything.
```

## 4. Cập nhật Skill

### 4.1. ChatGPT

Bản Skill trên ChatGPT độc lập với bản cài trên máy. `update.py` và learning store của Codex/Claude Code không tự động đồng bộ lên ChatGPT. Khi GitHub có bản mới, đóng gói lại hoặc gửi prompt trên để chuẩn bị bản mới, sau đó cập nhật Skill trên ChatGPT và tránh giữ đồng thời hai bản đang hoạt động.

### 4.2. Coding agent (cập nhật bằng một lệnh)

Sau khi cài Vmax Workflow từ repository, chạy lệnh sau từ bất kỳ thư mục nào (PowerShell, Bash hoặc Zsh; dùng `python3` nếu cần):

```sh
python "$HOME/.agents/skills/vmax-workflow/scripts/update.py"
```

Không cần `git pull` repository đã clone. Updater lấy commit mới nhất trên branch `main` của repository chính thức, kiểm tra phiên bản trong `VERSION`, lịch sử commit, manifest và hash SHA-256 của các file Skill. Nếu commit mới chỉ sửa README hoặc nội dung ngoài Skill, updater chỉ cập nhật metadata khi cần. Nếu Skill thay đổi trong commit mới cùng phiên bản, updater vẫn cập nhật.

Để kiểm tra trước mà không thay thế Skill:

```sh
python "$HOME/.agents/skills/vmax-workflow/scripts/update.py" --check
```

Updater từ chối ghi đè nếu phát hiện file local bị sửa, file mới ngoài manifest, phiên bản thấp hơn, lịch sử commit phân nhánh hoặc cấu hình liên kết không hợp lệ. Khi có thay đổi, bản Skill cũ và manifest được sao lưu tại `~/.vmax-agent-workflow/update-backups/<id>/`. Nếu gặp lỗi trong quá trình thay thế, script cố gắng khôi phục bản cũ. Nếu bị ngắt đột ngột hoặc rollback thất bại, giữ nguyên backup và kiểm tra lại trước khi chạy tiếp.

Đóng các session Codex/Claude Code trước khi cập nhật rồi mở session mới sau khi hoàn tất. Hai agent dùng chung bản Skill, vì vậy chỉ cần cập nhật một lần. Updater không sửa các quy tắc đã học, không tự đồng bộ ChatGPT, không chạy script mới tải về trong quá trình update và không chạy nền.

Nếu bạn cài từ ZIP thay vì Git clone, manifest có thể không chứa commit ban đầu. Script vẫn kiểm tra hash và VERSION nhưng sẽ từ chối thay thế nội dung khác có cùng phiên bản nếu không xác định được lịch sử commit. Khuyến nghị cài từ Git clone để hỗ trợ cập nhật theo từng commit.

## 5. Cơ chế học có kiểm soát

Script quản lý quy tắc chỉ sử dụng Python standard library. Codex và Claude Code trên cùng một tài khoản hệ điều hành dùng chung kho dữ liệu tại `~/.vmax-agent-workflow`.

Agent có thể đề xuất quy tắc có khả năng áp dụng lâu dài, kèm bằng chứng và đánh giá so với các quy tắc hiện có. Quy tắc chỉ được kích hoạt theo cơ chế xác nhận đã quy định. Proposal riêng biệt, append-only events, writer lock và revision checking giúp tránh ghi đè khi nhiều agent cập nhật đồng thời.

Từ thư mục repository đã clone (hoặc sử dụng đường dẫn script đã cài):

```sh
python vmax-workflow/scripts/learn.py list
python vmax-workflow/scripts/learn.py pending
python vmax-workflow/scripts/learn.py list --topic verification
```

Xem [quy trình học và cập nhật quy tắc](vmax-workflow/references/learning.md) để biết cấu trúc proposal, cách kích hoạt và thu hồi quy tắc.

Các bài học được lưu local. Không commit lịch sử cá nhân, nội dung chat, secrets hoặc quyền hạn riêng của dự án. Đây là cơ chế phối hợp giữa các agent, không phải security boundary và không tự xác minh được tính đúng đắn về mặt ngữ nghĩa. Agent vẫn phải độc lập kiểm tra bằng chứng và xung đột trước khi cập nhật.

## 6. Gỡ cài đặt cho coding agent

### 6.1. Gỡ cài đặt bằng AI coding agent

Nếu muốn agent tự gỡ cài đặt, hãy gửi prompt sau trong Codex hoặc Claude Code. Đóng các session khác đang sử dụng Skill trước khi thực hiện.

```text
Uninstall Vmax Workflow from my user-level Codex and Claude Code configuration.

Read the README at https://github.com/longzu-ComputerScience/vmax-workflow and inspect the actual installation, including CODEX_HOME, CLAUDE_CONFIG_DIR, the installation manifest, and the shared skill link. Check for active updates, writers, and other sessions before making changes.

Back up the current skill, manifest, and affected instruction files. Remove only the Vmax Workflow bootstrap block (and its exact heading if present) from AGENTS.md and CLAUDE.md. Remove the verified Claude junction or symlink itself, not its target through the link, then remove the verified canonical Vmax Workflow skill directory. Archive the installation manifest and remove the active copy so a later reinstall can succeed.

Preserve learned rules, proposals, event history, existing backups, unrelated instructions, other skills, and project repositories. Do not uninstall Codex or Claude Code. Do not delete or overwrite unexpected files or follow unexpected links; stop and report conflicts. Verify that the skill and its bootstrap references are no longer active, that the preserved data is intact, and report what was removed, backed up, or left unchanged.
```

### 6.2. Gỡ cài đặt thủ công

Để gỡ cài đặt, đóng các session agent, xóa riêng khối hướng dẫn `vmax-workflow` có marker trong hai file cấu hình cấp người dùng, sau đó xóa directory junction hoặc symbolic link của Claude Code (không xóa qua liên kết đến thư mục gốc). Chỉ xóa bản Skill gốc nếu không còn sử dụng. Giữ lại kho quy tắc học được và backup trừ khi bạn muốn xóa chúng.

Để có thể cài lại sau này, sao lưu và xóa riêng manifest cài đặt đang hoạt động (`~/.vmax-agent-workflow/installation.json`) sau khi gỡ Skill thành công. Không xóa toàn bộ thư mục `~/.vmax-agent-workflow/`.

## 7. Cấu trúc và kiểm thử

- [SKILL.md](vmax-workflow/SKILL.md): entrypoint và các nguyên tắc làm việc.
- [references/](vmax-workflow/references): nghiên cứu, tiêu chuẩn chất lượng, ràng buộc dự án và cơ chế học.
- [scripts/](vmax-workflow/scripts): installer, updater, kho quy tắc và bộ kiểm thử.
- [agents/openai.yaml](vmax-workflow/agents/openai.yaml): metadata của Skill.

Chạy toàn bộ bộ kiểm thử độc lập (learning store, installer và updater):

```sh
python -B -m unittest discover -s vmax-workflow/scripts -p 'test_*.py' -v
```

Các test sử dụng Git repository và hồ sơ người dùng tạm. Chúng kiểm tra proposal đồng thời, writer lock, revision, audit history, cài đặt lại, cập nhật theo commit, conflict, downgrade và rollback; đồng thời xác minh các bài học không thay đổi sau update. Kết quả kiểm thử không chứng minh rằng mọi model luôn tuân thủ hướng dẫn hoặc Skill cải thiện mọi nhiệm vụ.

## 8. Tài liệu tham khảo

- [Codex skills](https://developers.openai.com/codex/skills/)
- [Codex global instructions](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

Repository được công khai nhưng hiện chưa có giấy phép mã nguồn mở (LICENSE) cụ thể.
