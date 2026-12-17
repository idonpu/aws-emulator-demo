## 概要
AWS Emulatorを単体のコンテナとして動作させ、別のコンテナから接続するデモ環境です。

## 構成概要

```mermaid
graph TD
    Host["ホストマシン<br/>(VS Code)"] -->|"Dev Containers で接続"| CLI

    subgraph Docker["Docker Compose"]
        subgraph CLI["awscli コンテナ"]
            AWS["aws CLI"]
            SOCAT["socat<br/>127.0.0.1:9297 を中継"]
            AWS -->|"HTTPS 127.0.0.1:9297"| SOCAT
        end

        EMU["aws-emulator コンテナ<br/>:9297"]
        VOL[("emulator-data ボリューム<br/>/home/emulator/.aws/emulator/9297/<br/>config・emulator_credentials・ca.pem")]

        SOCAT -->|"TCP aws-emulator:9297"| EMU
        EMU -->|"書き込み (rw)"| VOL
        VOL -.->|"読み取り専用 (ro)"| AWS
    end
```

| サービス | 役割 |
|---|---|
| `awscli` | AWS CLIを実行するコンテナ。Dev Containersで開く対象。socatでエミュレータへ中継する |
| `aws-emulator` | AWS Emulator本体。ポート9297で待ち受け、証明書や認証情報をボリュームに生成する |
| `emulator-data` | エミュレータが生成した証明書・認証情報・設定の共有ボリューム。`awscli` 側は読み取り専用 |


## ディレクトリ構成
 
```
aws-emulator-demo/
├── .devcontainer/
│   ├── devcontainer.json
│   ├── docker-compose.yml
│   ├── awscli/
│   │   └── Dockerfile           # AWS CLIの開発用イメージ
│   └── emulator/
│       └── Dockerfile           # AWS Emulator のイメージ
├── test_s3.py                   # AWS SDKテストコード
└── README.md
```

## 使い方

### Dev Container起動
1. VS Code でこのフォルダを開く
2. コマンドパレットから `Dev Containers: Reopen in Container` を実行

### テストコマンド実行
```bash
# エミュレータコンテナの認証情報確認
ls -la /home/emulator/.aws/emulator/9297/

# ログイン確認
aws sts get-caller-identity

# S3作成(AWS CLI)
aws s3 mb s3://test-bucket
echo "hello" | aws s3 cp - s3://test-bucket/hello.txt
aws s3 ls s3://test-bucket/
aws s3 rm s3://test-bucket/hello.txt
aws s3 rb s3://test-bucket

# S3作成(AWS SDK)
python3 test_s3.py
aws s3 ls
aws s3 rb s3://test-bucket
```

## 後片付け

### Dev Container停止
1. コマンドパレットから `Dev Containers: Reopen Folder Locally` を実行

### コンテナ削除
```bash
# ディレクトリ移動
cd .devcontainer

# コンテナ停止、ボリューム、イメージ削除
docker compose -p aws-emulator-demo_devcontainer down -v --rmi all

# ビルドキャッシュ削除
docker builder prune -a
```