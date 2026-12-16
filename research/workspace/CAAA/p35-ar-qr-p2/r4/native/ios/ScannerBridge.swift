// Reference adapter: Apple VisionKit, no third-party decoder or cloud.
// iOS 16+, supported hardware, NSCameraUsageDescription required.
// Xcode/iOS SDK and physical device NOT available in Linux build environment.
import UIKit
import VisionKit
import Vision

@available(iOS 16.0, *)
final class ScannerBridge: NSObject, DataScannerViewControllerDelegate {
    struct Observation {
        let payload: String
        let corners: [CGPoint] // View coordinate points, not pixels or 3D pose
    }
    var onFrame: (([Observation], TimeInterval) -> Void)?
    var onUnavailable: ((Error) -> Void)?
    private weak var scanner: DataScannerViewController?
    func makeScanner() -> DataScannerViewController? {
        guard DataScannerViewController.isSupported,
              DataScannerViewController.isAvailable else { return nil }
        let vc = DataScannerViewController(recognizedDataTypes: [.barcode(symbologies: [.qr])],
             qualityLevel: .balanced, recognizesMultipleItems: true,
             isHighFrameRateTrackingEnabled: true, isPinchToZoomEnabled: true,
             isGuidanceEnabled: true, isHighlightingEnabled: false)
        vc.delegate = self
        scanner = vc
        return vc
    }
    func start() throws { try scanner?.startScanning() }
    func stop() { scanner?.stopScanning(); onFrame?([], ProcessInfo.processInfo.systemUptime) }
    private func publish(_ items: [RecognizedItem]) {
        let observations = items.compactMap { item -> Observation? in
            guard case .barcode(let barcode) = item, let payload = barcode.payloadStringValue else { return nil }
            let b = barcode.bounds
            return Observation(payload: payload, corners: [b.topLeft,b.topRight,b.bottomRight,b.bottomLeft])
        }
        onFrame?(observations, ProcessInfo.processInfo.systemUptime)
    }
    func dataScanner(_ dataScanner: DataScannerViewController, didAdd addedItems: [RecognizedItem], allItems: [RecognizedItem]) { publish(allItems) }
    func dataScanner(_ dataScanner: DataScannerViewController, didUpdate updatedItems: [RecognizedItem], allItems: [RecognizedItem]) { publish(allItems) }
    func dataScanner(_ dataScanner: DataScannerViewController, didRemove removedItems: [RecognizedItem], allItems: [RecognizedItem]) { publish(allItems) }
    func dataScanner(_ dataScanner: DataScannerViewController, becameUnavailableWithError error: DataScannerViewController.ScanningUnavailable) { stop(); onUnavailable?(error) }
}
