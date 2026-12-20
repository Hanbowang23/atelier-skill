# 私人参考

用户希望贴合个人口味时，可看本次指定的原作与原话，或从私人 Library 读取 atelier-profile.json。多份按 profileId、版本和用户指定来源区分。用户要求跳过历史时不查档案。无权访问时说明范围，不猜测缺失内容。

## 取证

`python3 scripts/taste.py find PROFILE 场景 关键词 --evidence` 按选择分组，返回出处、选择、原话和适用范围，省略旧推测和图片。省略关键词可看同类场景；提供关键词可跨场景召回。--alias 增加同义场景，--limit 每组默认 3 条，0 不限。需要完整上下文用 --grouped 或核对获准原图。脚本只按字面检索。

原话与推测分开。看反例、场景与最新更正。一次选择只说明那次比较；都喜欢、都不选和相近分别保留。证据不足时可不预测，别让旧结论淘汰新方向。

预测前用 --exclude 隔离目标及衍生稿，可重复传 id、family、projectId、source 或 pair 内标识。holdout、revoked、excluded 也会排除。未标记的同源作品需另查，未隔离只算复盘。

## 存档

仅按明确要求写入私人档案，不把个人数据放进技能、公共作品或对外工具。兼容 schema 1，空档案为 `{"schema":1,"revision":0,"records":[]}`。每条保留 id、scene、title、choice、reason（原话）、hypothesis（推测）、source、tags（字符串数组）和扩展字段。原因未知留空。choice 可为 like、dislike、A、B、both、neither、neutral、project。保留适用范围、原图来源与展示顺序。pair 的 A、B 存私人标识，image 与 imageB 可存 PNG、JPEG、WebP 预览。

按版本条件更新前读最新档案，按 id 去重、合并非冲突记录并回读核对。有歧义保留双方待确认。更正或删除同步撤销失效解释，删除记录时清除随附预览，原始外部文件另需授权。不得把缺失视作删除。无法同步时明示。离线预填用 `python3 scripts/taste.py build PROFILE NEW.html`，仅本机保存，跨设备需主动导出。每件作品尽量用唯一来源，共用来源可能被一起排除。手册要求完整字段和非负整数 revision。source 可为字符串或结构化对象，对象在表单中只读。

命名手册只合并记录，导入不切换身份。需要另一身份时用另一份预填手册。遇到身份错位先导出本机原始备份，核对后用备份生成新手册。只读状态下更改须另行导出。遇到并发冲突保留手头输入，重新打开最新档案后再合并。
