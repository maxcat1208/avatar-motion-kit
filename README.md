# Avatar Motion Review

从星澜的 29 版造型迭代中整理出的 3D 角色检查技能。适合会做出角色、却总在转头、挥手或迈步时发现哪里不对劲的创作者。

[打开技能](skills/avatar-motion-review/SKILL.md) · [造型案例](skills/avatar-motion-review/references/workshop.md) · [实测步态](skills/avatar-motion-review/references/stride.md)

## 一分钟试跑

在项目根目录执行下方命令。只需 Python 3.9+ 标准库，无需模型、引擎或账号。

```sh
cd skills/avatar-motion-review
python scripts/check_stride.py references/before.json references/after.json
python scripts/check_contact.py references/contacts.json --max-drift 0.00001
```

同一个角色，鞋底在支撑期都保持接地，但旧动作在着地前出现明显折返。试着对两个输入分别加上 `--max-acceleration 10000`，检查脚本能否只拦下旧版。这是样本自身的测试值。

第二条命令处理另一次问题。角色的腿保持同一姿势、身体却向前移动。修正后用 60 帧的世界坐标核对鞋底漂移，跳过支点变化的瞬间。

## 在 Codex 中使用

复制整个 `skills/avatar-motion-review` 目录到项目的 `.agents/skills/` 或个人技能目录。重新载入后可以这样调用。

> 用 $avatar-motion-review 看这两版角色走路视频，定位落地前的抖动。先告诉我哪几帧最有问题，再核查骨盆、膝和踝的轨迹。

> 用 $avatar-motion-review 复查三分之二侧脸的远侧发量、抱书时的手腕和放下来的兜帽。保留已经确认的正脸。

## 内容范围

包含工作方法、检测脚本和匿名关节和鞋底接触采样。没有角色模型、原画、视频、聊天记录或应用运行依赖。可提交复现步骤或脱敏后的数据样本改进检查方法。

在项目根目录执行 `python -m unittest discover -s tests` 可验证两版样本、周期首尾和错误输入。
