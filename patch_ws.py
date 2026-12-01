import io
p = r"D:\111\game\ThornSin\ThornSinGallery\desktop_host\WebServer.cs"
s = io.open(p, encoding="utf-8").read()
s = s.replace("foreach (var a in atts) target[a.Key] = a.Value?.DeepClone();",
              "foreach (var a in atts) target[a.Key] = DeepCopy(a.Value);")
helper = """
        private static JsonNode DeepCopy(JsonNode node)
        {
            return node == null ? null : JsonNode.Parse(node.ToJsonString());
        }
"""
anchor = "        private static JsonNode SkinAttachments(JsonNode skins, string name)"
assert anchor in s
s = s.replace(anchor, helper + "\n" + anchor, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("deep copy helper")
