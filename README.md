## 概要
AWS Emulatorを単体のコンテナとして動作させ、別のコンテナから接続するデモ環境です。

## 構成概要

- `awscliコンテナ` は `network_mode: "service:aws-emulator"` で`aws-emulator コンテナ`とネットワークを共有するため、`https://127.0.0.1:9297` で接続できます。
- エミュレータが起動時に生成する証明書・認証情報は、共有ボリューム `emulator-data` 経由で `awscli` から読み取ります(`:ro`)。

```mermaid
graph TD
    A["ホストマシン"] -->|"Dev Containers で接続"| B

    subgraph Docker["Docker (docker-compose)"]
        B["awscli コンテナ"]
        C["aws-emulator コンテナ"]
        V[("emulator-data ボリューム<br/>~/.aws/emulator/9297/<br/>config・credentials・ca.pem")]
    end

    B -->|"HTTPS 127.0.0.1:9297"| C
    C -->|"書き込み"| V
    V -->|"読み取り専用"| B
```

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

## 検証方法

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
aws s3 rm s3://test-bucket/hello.txt
aws s3 rb s3://test-bucket
```

## 後片付け
```bash
# コンテナ停止、ボリューム、イメージ削除
docker compose down -v --rmi all

# ビルドキャッシュ削除
docker builder prune -a
```