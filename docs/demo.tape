# Record the README demo GIF with vhs (https://github.com/charmbracelet/vhs):
#   pip install -e . && vhs docs/demo.tape
Output docs/demo.gif
Set FontSize 16
Set Width 1200
Set Height 720
Set Theme "GitHub Dark"
Set TypingSpeed 40ms

Type "premortem --demo | head -26"
Enter
Sleep 4s
Type "premortem examples/bulk-edit.md -q --fail-on kill; echo exit=$?"
Enter
Sleep 2s
Type "premortem examples/ai-standup-digest.md --out-dir premortem-report -q --fail-on kill; echo exit=$?"
Enter
Sleep 3s
Type "ls premortem-report"
Enter
Sleep 3s
