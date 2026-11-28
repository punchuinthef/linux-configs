-------------------
---- AUTOSTART ----
-------------------
hl.on("hyprland.start", function ()
  hl.exec_cmd("dunst & hyprpaper & quickshell")
  hl.exec_cmd("hypridle")
  hl.exec_cmd("copyq")
  hl.exec_cmd("systemctl --user start hyprpolkitagent")
  hl.exec_cmd("hyprctl setcursor Moga-Light 24")
end)
