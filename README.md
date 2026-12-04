# night-shift-demo

夜勤係（Issue に `night-shift` ラベルを付けると、夜のうちに Claude Code が draft PR を作る仕組み）を見せるための、小さな見本のリポジトリ。

中身は読書メモの CLI。Python の標準ライブラリだけで動く。

```sh
python3 -m bookmemo add "コンビニ人間" --author "村田沙耶香" --rating 4
python3 -m bookmemo add "推し、燃ゆ" --finished 2026-11-30   # 読み終えた日つきで足す
python3 -m bookmemo finish "コンビニ人間"                  # 読み終えた日を記録（省略すると今日。--date 2026-12-01 で指定）
python3 -m bookmemo list
python3 -m bookmemo list --finished                         # 読み終えた本だけ
python3 -m bookmemo delete "コンビニ人間"
python3 -m unittest
```
