FROM darkos-ga36:power-prototype
COPY --chmod=755 overlay /
RUN chmod 644 /home/player/.emulationstation/es_input.cfg /usr/share/libretro/autoconfig/udev/GA36-MB.cfg && \
    chown -R player:player /home/player && \
+    test ! -e /etc/emulationstation/es_input.cfg && \
+    ln -s /home/player/.emulationstation/es_input.cfg /etc/emulationstation/es_input.cfg
RUN printf '\njoypad_autoconfig_dir = "/usr/share/libretro/autoconfig"\ninput_enable_hotkey_btn = "10"\ninput_exit_emulator_btn = "9"\ninput_menu_toggle_btn = "2"\n' >> /home/player/.config/retroarch/retroarch.cfg
