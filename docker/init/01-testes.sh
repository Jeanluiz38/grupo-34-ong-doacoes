# O entrypoint do MySQL executa este arquivo ao inicializar um volume vazio.
# Limita a permissão adicional à base descartável criada pelo Django.
(
    set -eu
    case "$MYSQL_DATABASE$MYSQL_USER" in
        *[!a-zA-Z0-9_]*) echo "Use letras, números e _ no nome da base e do usuário" >&2; exit 1 ;;
    esac
    base=$(printf 'test_%s' "$MYSQL_DATABASE" | sed 's/_/\\_/g')
    MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql --protocol=socket -uroot \
        -e "GRANT ALL ON \`$base\`.* TO '$MYSQL_USER'@'%';"
)
