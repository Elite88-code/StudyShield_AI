import winsound

winsound.Beep(400, 800)

winsound.PlaySound(
"alert.wav",
winsound.SND_FILENAME | winsound.SND_ASYNC
)