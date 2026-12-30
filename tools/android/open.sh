# Чистый запуск мини-приложения. Ссылка в одинарных кавычках, & не экранировать.
export PATH=$PATH:/c/Android/sdk/platform-tools MSYS_NO_PATHCONV=1
adb shell am force-stop org.telegram.messenger.web; sleep 1
adb shell am start -n org.telegram.messenger.web/org.telegram.messenger.DefaultIcon >/dev/null 2>&1; sleep 5
adb shell "am start -a android.intent.action.VIEW -d 'tg://resolve?domain=physics112_bot&startapp' org.telegram.messenger.web" >/dev/null 2>&1
for i in $(seq 15); do adb shell 'cat /proc/net/unix' | grep -aq webview_devtools && break; sleep 1; done; sleep 6
