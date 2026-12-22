# Steps for the scheduled Facebook posts (23, 26 and 28 Dec 2026)

Wei Ming approved these exact three posts for these dates on 22 Dec 2026. Post only the one the task names.
Text: the matching numbered block in `marketing/drafts-2026-12-22.md`, unchanged, without the ``` lines.

## Before posting
1. Use Claude in Chrome, in a new tab: https://www.facebook.com/primaxsmarketing. If Chrome is not connected or Facebook is signed out, stop and tell Wei Ming. Never enter a password or solve a CAPTCHA.
2. If the Page already shows this post, do not post again: go to "After posting".
3. If today is more than 2 days after the planned date, do not post: tell Wei Ming and ask.
4. The composer must be acting as the Page, Primaxs Marketing, not as a person.

## Posting
1. Close any 推送通知请求 dialog first; it silently blocks the composer.
2. Open 分享新鲜事 on the Page (not Business Suite, which cannot share to groups).
3. Attach the image FIRST. Never open the native file dialog: replace `HTMLElement.prototype.click` so it ignores `input[type=file]` (keep the original in a variable and put it back; never `delete` it), click 照片/视频, then use file_upload on that input.
4. Focus the contenteditable and paste the text with a synthetic ClipboardEvent (DataTransfer, text/plain). Do not type it. Compare the text and check that the image is visible.
5. 下一页 → 帖子设置 → 分享到小组. Tick by name, with JS inside the topmost dialog, only the groups the task names. If one is missing, skip it and report it; add no other group. Confirm with a JS `.click()` on 完成.
6. Take one screenshot to check, then 发帖. Post live: scheduling turns group sharing off. Decline any upsell (以后再说) and any boost or paid option.
7. Stay on the page until 发布中 finishes, about 10 seconds or more.

## After posting
1. Verify on the Page and in /notifications ("你的帖子已交叉发布到 …"; some groups wait for admin approval). Retry at most once, and only if the post is clearly not on the Page.
2. Reply to nobody and send no messages. If there are new comments or messages, list them for Wei Ming.
3. Add one line with the result to `marketing/social-queue.md`, commit only that file, and push:
   `git push -q https://777777-7@github.com/777777-7/tanko-website-1-.git main`
   Never commit `handover/`.
4. Close the tab you opened. Report in plain English, 5 lines or fewer: posted or not, which groups, anything Wei Ming must do.
