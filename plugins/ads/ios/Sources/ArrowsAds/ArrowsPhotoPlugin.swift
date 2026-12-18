import Capacitor
import PhotosUI
import UIKit

/// Lets the player choose one photo as the game's background. This is the iPhone's own picker: it runs outside the app,
/// so the game needs no photo permission and sees only the picture that was chosen. Nothing leaves the phone.
@objc(ArrowsPhotoPlugin)
public class ArrowsPhotoPlugin: CAPPlugin, CAPBridgedPlugin, PHPickerViewControllerDelegate, UIAdaptivePresentationControllerDelegate {
    public let identifier = "ArrowsPhotoPlugin"
    public let jsName = "ArrowsPhoto"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "pick", returnType: CAPPluginReturnPromise)
    ]
    private var waiting: CAPPluginCall?

    /// -> { data: base64 JPEG }, or {} when the player closed the picker
    @objc func pick(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard self.waiting == nil, let screen = self.bridge?.viewController else { return call.reject("busy") }
            self.waiting = call
            var setup = PHPickerConfiguration()
            setup.filter = .images
            setup.selectionLimit = 1
            let picker = PHPickerViewController(configuration: setup)
            picker.delegate = self
            screen.present(picker, animated: true) { picker.presentationController?.delegate = self }
        }
    }

    private func finish(_ data: Data?, _ error: String? = nil) {
        DispatchQueue.main.async {
            guard let call = self.waiting else { return }
            self.waiting = nil
            if let error = error { return call.reject(error) }
            if let data = data { call.resolve(["data": data.base64EncodedString()]) } else { call.resolve([:]) }
        }
    }

    public func presentationControllerDidDismiss(_ controller: UIPresentationController) { finish(nil) }

    public func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        picker.dismiss(animated: true)
        guard let item = results.first?.itemProvider else { return finish(nil) }
        guard item.canLoadObject(ofClass: UIImage.self) else { return finish(nil, "not a picture") }
        item.loadObject(ofClass: UIImage.self) { object, _ in
            guard let image = object as? UIImage, image.size.width > 0, image.size.height > 0 else { return self.finish(nil, "could not open it") }
            // drawing it again turns it upright, shrinks it and leaves out where and when it was taken
            let scale = min(1, 1600 / max(image.size.width, image.size.height))
            let size = CGSize(width: max(1, image.size.width * scale), height: max(1, image.size.height * scale))
            let format = UIGraphicsImageRendererFormat()
            format.scale = 1
            let small = UIGraphicsImageRenderer(size: size, format: format).jpegData(withCompressionQuality: 0.85) { _ in image.draw(in: CGRect(origin: .zero, size: size)) }
            self.finish(small)
        }
    }
}
