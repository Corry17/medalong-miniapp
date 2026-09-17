#!/usr/bin/env bash
# 被 deploy / migrate / rollback source，不要直接执行。
# 用法：source 后调用 load_deploy_env <test|prod>

load_deploy_env() {
    local env="${1:-}"
    case "$env" in
        test | prod) ;;
        *)
            echo "用法: $(basename "$0") <test|prod> ..." >&2
            echo "  test  测试环境（体验版 / 联调）" >&2
            echo "  prod  生产环境" >&2
            exit 1
            ;;
    esac

    APP_DEPLOY_ENV="$env"
    ENV_FILE="$ROOT/deploy/env/.env.${env}"
    ENV_EXAMPLE="$ROOT/deploy/env/.env.${env}.example"
    COMPOSE_SRC="$ROOT/deploy/compose/docker-compose.${env}.yml"
    NGINX_SRC="$ROOT/deploy/nginx/medalong.${env}.conf"

    if [[ ! -f "$ENV_FILE" ]]; then
        echo "缺少 $ENV_FILE，请先执行: cp $ENV_EXAMPLE $ENV_FILE" >&2
        exit 1
    fi
    [[ -f "$COMPOSE_SRC" ]] || { echo "缺少 $COMPOSE_SRC" >&2; exit 1; }
    [[ -f "$NGINX_SRC" ]] || { echo "缺少 $NGINX_SRC" >&2; exit 1; }

    set -a
    # shellcheck disable=SC1090
    source "$ENV_FILE"
    set +a

    : "${DEPLOY_HOST:?DEPLOY_HOST 未在 $ENV_FILE 中设置}"
    : "${DEPLOY_PATH:?DEPLOY_PATH 未在 $ENV_FILE 中设置}"
    : "${IMAGE_REGISTRY:?IMAGE_REGISTRY 未在 $ENV_FILE 中设置}"

    REMOTE_COMPOSE="$DEPLOY_PATH/compose/docker-compose.${env}.yml"
    REMOTE_ENV="$DEPLOY_PATH/env/.env.${env}"
    REMOTE_NGINX="$DEPLOY_PATH/nginx/medalong.${env}.conf"
}

# 在远端执行 docker compose，自动带上对应 env-file。
# 其余参数原样传给 docker compose，例如：remote_compose up -d
remote_compose() {
    ssh "$DEPLOY_HOST" \
        "cd $DEPLOY_PATH && IMAGE_TAG=${IMAGE_TAG:-} IMAGE_REGISTRY=${IMAGE_REGISTRY:-} docker compose -f $REMOTE_COMPOSE --env-file $REMOTE_ENV $*"
}
