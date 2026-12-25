extends SceneTree
# 엔진과 부품들의 라이선스 전문을 적는다. godot --headless --path . -s snow/site/licenses.gd
func _initialize():
	var out := FileAccess.open("res://snow/site/licenses.txt", FileAccess.WRITE)
	out.store_line("Godot Engine\n\n" + Engine.get_license_text() + "\n\n===== Third-party components =====\n")
	for c in Engine.get_copyright_info():
		out.store_line(c.name)
		for p in c.parts:
			out.store_line("  " + "\n  ".join(p.copyright.map(func(x): return "(c) " + x) if p.copyright is Array else Array(p.copyright).map(func(x): return "(c) " + x)) + "\n  License: " + p.license)
		out.store_line("")
	out.store_line("===== License texts =====\n")
	var all := Engine.get_license_info()
	for n in all:
		out.store_line("----- " + n + " -----\n" + all[n] + "\n")
	quit()
