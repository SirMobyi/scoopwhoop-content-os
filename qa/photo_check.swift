// Photo gate: is text sitting on a face, and can the white logo be seen? Runs on this Mac only.
// usage: swift qa/photo_check.swift slide.png [more.png ...]   text on a face fails; a pale logo area only warns, because live posts were not measured for it
import Vision
import AppKit
var bad = 0
for p in CommandLine.arguments.dropFirst() {
  guard let im = NSImage(contentsOfFile: p), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(p, "unreadable"); bad += 1; continue }
  let W = CGFloat(cg.width), H = CGFloat(cg.height), h = VNImageRequestHandler(cgImage: cg)
  let f = VNDetectFaceRectanglesRequest(), t = VNRecognizeTextRequest(); t.recognitionLevel = .accurate
  try? h.perform([f, t])
  func box(_ b: CGRect) -> CGRect { CGRect(x: b.minX*W, y: (1-b.maxY)*H, width: b.width*W, height: b.height*H) }
  var msg: [String] = [], warn: [String] = []
  for face in (f.results ?? []).map({ box($0.boundingBox) }) where face.width > 90 {
    for x in t.results ?? [] { let r = box(x.boundingBox), o = r.intersection(face)
      if r.height > 24, !o.isNull, o.width*o.height > 0.06*face.width*face.height { msg.append("text on face: \"\(x.topCandidates(1).first?.string ?? "")\"") } }
  }
  // logo zone x49-153 y43-127: brightness of the photo in a ring around the logo
  let rep = NSBitmapImageRep(cgImage: cg); var s = 0.0, n = 0.0
  for y in stride(from: 30, to: 140, by: 4) { for x in stride(from: 36, to: 168, by: 4) where x < 46 || x > 156 || y < 40 || y > 130 {
    if let c = rep.colorAt(x: x, y: y)?.usingColorSpace(.sRGB) { if c.blueComponent < 0.5 && c.redComponent > 0.7 { continue }   // yellow Faceoff background: its logo has a black outline
      s += 0.2126*c.redComponent + 0.7152*c.greenComponent + 0.0722*c.blueComponent; n += 1 } } }
  if n > 0, s/n > 0.68 { warn.append(String(format: "white logo on a pale area (brightness %.2f)", s/n)) }
  print(!msg.isEmpty ? "FAIL" : warn.isEmpty ? "ok  " : "WARN", p.split(separator: "/").suffix(2).joined(separator: "/"), (msg + warn).joined(separator: " | ")); bad += msg.isEmpty ? 0 : 1
}
exit(bad > 0 ? 1 : 0)
