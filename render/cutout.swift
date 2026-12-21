// Remove a photo's background on this Mac (Vision framework, nothing uploaded). usage: swift cutout.swift in.jpg out.png [crop] [one]
// "one" keeps only the most central person, for photos with other people behind them.
import Vision
import AppKit
import CoreImage
let a = CommandLine.arguments
let img = CIImage(contentsOf: URL(fileURLWithPath: a[1]), options: [.applyOrientationProperty: true])!
let h = VNImageRequestHandler(ciImage: img)
let crop = a.contains("crop")
let fg = VNGenerateForegroundInstanceMaskRequest()
let pp = VNGeneratePersonInstanceMaskRequest()
try h.perform(a.contains("one") ? [pp] : [fg])
guard let o = (a.contains("one") ? pp.results?.first : fg.results?.first) else { print("no subject found"); exit(1) }
var keep = o.allInstances
if a.contains("one") {   // count each person's pixels in the middle fifth of the frame
  let m = o.instanceMask; CVPixelBufferLockBaseAddress(m, .readOnly)
  let w = CVPixelBufferGetWidth(m), hh = CVPixelBufferGetHeight(m), row = CVPixelBufferGetBytesPerRow(m), b = CVPixelBufferGetBaseAddress(m)!.assumingMemoryBound(to: UInt8.self)
  var n = [Int](repeating: 0, count: 256)
  for y in 0..<hh { for x in (w*2/5)..<(w*3/5) { n[Int(b[y*row+x])] += 1 } }
  CVPixelBufferUnlockBaseAddress(m, .readOnly)
  if let best = o.allInstances.max(by: { n[$0] < n[$1] }) { keep = IndexSet(integer: best) }
}
let buf = try o.generateMaskedImage(ofInstances: keep, from: h, croppedToInstancesExtent: crop)
let out = CIImage(cvPixelBuffer: buf)
try CIContext().writePNGRepresentation(of: out, to: URL(fileURLWithPath: a[2]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("ok", a[2], out.extent.size)
