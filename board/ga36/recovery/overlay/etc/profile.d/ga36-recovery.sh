if [ "$(id -un)" = recovery ]; then
    printf '\nGA36 - console local de recuperacao\n'
    printf 'ga36-recovery-status : consultar estado e logs\n'
    printf 'sudo ga36-diagnostics : coletar diagnostico\n'
    printf 'sudo -i : acesso administrativo local\n'
    printf 'sudo poweroff : desligar com seguranca\n'
    printf 'Para sair do modo solicitado, remova /roms/RECOVERY.txt e reinicie.\n\n'
fi
