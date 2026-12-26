---
name: avatar-motion-review
description: Review and refine stylized 3D avatars in Blender, Three.js or a game engine. Use for likeness drift across views, flat or clipping hair, thumb and grip problems, garment contact, jerky walk loops, and moving a working rig into a live scene. 适用于多视图角色还原、手部绑定、布料穿模、步态与实机场景验收。
---

# 让角色在动起来以后仍像她自己

先确认这是评审、修改还是发布。按需求保留已认可的脸、配色、动作和角色选择。只改用户指定的项目，先保留一份可回看的基线。处理真实运行场景时，把造型实验和角色的记忆、会话、行为数据分开。

## 先复现，再定位

1. 记录用户看到异常时的视角、姿态、时间点和速度。保留原速视频，再慢放定位。静帧正常时，重点检查前后几帧和播放时钟。
2. 锁定镜头投影、焦距、画幅、脚底平面、身高和姿势。在同一尺度并排放参考、修改前和修改后。优先对齐用户选定的主视图。其它视角只用于补充看不见的结构。记录互相矛盾的地方。
3. 切换到骨架、素体、单层衣物或无发模式，每次只去掉一层。找出第一个产生问题的层级，区分网格、骨骼、权重、求解、材质和场景变换。
4. 按症状选检验方法，先看最差帧，再改最小一组参数。保留故障样本作为回归用例。

## 根据症状查阅

- 脸只在正面像、侧面像换头、头发扁或像纸壳、戴帽漏发，读 [头脸和头发](references/workshop.md#head)。
- 手像折纸、拇指像粘上去、抱书手臂瘪、袖口和裤腿穿模，读 [手、四肢和衣物](references/workshop.md#hands)。
- 斗篷悬空、兜帽放下后缩水、抬臂露肩，读 [肩线与连帽结构](references/workshop.md#cloak)。
- 走到末端顿一下或换支撑脚时抖，读 [步态检查与数据格式](references/stride.md)，用 `scripts/check_stride.py` 检查膝盖和离地高度，用 `scripts/check_contact.py` 核查地面滑步。只提供了视频时可做视觉分析，不能从视觉印象编造关节数字。
- 工坊正常，放入应用后出错，读 [实机接入](references/workshop.md#live)。

## 完成条件

重放用户指出的状态和一个容易破坏的相邻状态。步态至少看跨周期的连续播放，遮挡至少查正侧、斜后和运动极值。通过自动化后再检查实际渲染，尤其是透明材质、阴影和轮廓。分别报告观感、测量和没覆盖的部分。交付可打开的预览或前后对照，说明回退方式和是否已在实际应用生效。不要把形态键切换描述成连续物理仿真。
