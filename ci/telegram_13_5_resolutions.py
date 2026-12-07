"""Reviewed second batch for the exact Telegram 13.5 release.

Each entry must match both reviewed Git blobs. Unexpected source changes are
left unresolved rather than silently dropping a fork feature or upstream fix.
"""
from pathlib import PurePosixPath

REVIEWED = {
    'submodules/AccountContext/Sources/AgentChat.swift': ('f75c3ba3f4c','0d3e2efb778'),
    'submodules/Postbox/Sources/SeedConfiguration.swift': ('2d90b0efd1d','5f196c1a7a0'),
    'submodules/TelegramCore/BUILD': ('18a84905cf6','35c6c76a663'),
    'submodules/TelegramCore/Sources/State/ChatHistoryPreloadManager.swift': ('a2ad90436e6','27769ebc19b'),
    'submodules/TelegramCore/Sources/State/ManagedSynchronizePeerReadStates.swift': ('844a06008b0','23db535a0ea'),
    'submodules/TelegramCore/Sources/SyncCore/SyncCore_StandaloneAccountTransaction.swift': ('feb7fd5eacb','9fc2a6caa45'),
    'submodules/TelegramCore/Sources/TelegramEngine/Agent/TelegramEngineAgent.swift': ('29cfc215457','21fe4879a18'),
    'submodules/TelegramCore/Sources/TelegramEngine/Feed/TelegramEngineFeed.swift': ('17cae0757c9','75ff61c7fa4'),
    'submodules/TelegramUI/Components/Chat/ChatEmptyNode/Sources/ChatEmptyNode.swift': ('59e55f5019a','ac7f54bb5b2'),
    'submodules/TelegramUI/Components/Chat/ChatTextInputPanelNode/BUILD': ('158f6cdbd85','92481980974'),
    'submodules/TelegramUI/Components/HorizontalTabsComponent/Sources/HorizontalTabsComponent.swift': ('e2426373531','befddbbdbf1'),
    'submodules/TelegramUI/Components/NavigationExpansionTransition/Sources/NavigationExpansionRendererImpl.swift': ('f7b0240df2e','c5bc973f764'),
    'submodules/TelegramUI/Components/PeerInfo/PeerInfoPaneNode/Sources/PeerInfoNavigationButtons.swift': ('4cad7d6e826','e6a705ec63b'),
    'submodules/TelegramUI/Components/PeerInfo/PeerInfoVisualMediaPaneNode/BUILD': ('821d1970f9f','3310326a8ed'),
    'submodules/TelegramUI/Components/PeerSelectionController/Sources/PeerSelectionController.swift': ('115fb93507f','b196611a9a9'),
    'submodules/TelegramUI/Sources/MediaManager.swift': ('127ed97882c','5d611cda9fa'),
    'submodules/TelegramUI/Sources/SharedWakeupManager.swift': ('6acefa7411c','0e41f694984'),
}


def replace(s, old, new, n=1):
    if s.count(old) != n:
        raise ValueError(f'Expected {n} matches for {old[:100]!r}, found {s.count(old)}')
    return s.replace(old, new)


def transform(path, local, upstream):
    R = replace
    name = PurePosixPath(path).name
    s = upstream
    if name == 'AgentChat.swift':
        # The old placeholder model list is removed upstream in favour of real agent data.
        assert 'AgentChatPlaceholderOptions' not in upstream
        return s
    if name == 'SeedConfiguration.swift':
        s = R(s, '    public let mergeMessageAttributes:', '    public let mergeLocalMessageAttributes: (String, [MessageAttribute], inout [MessageAttribute]) -> Void\n    public let mergeMessageAttributes:')
        s = R(s, '        displaySavedMessagesAsTopicListPreferencesKey: ValueBoxKey,\n', '        displaySavedMessagesAsTopicListPreferencesKey: ValueBoxKey,\n        mergeLocalMessageAttributes: @escaping (String, [MessageAttribute], inout [MessageAttribute]) -> Void = { _, _, _ in },\n')
        return R(s, '        self.mergeMessageAttributes = mergeMessageAttributes\n', '        self.mergeMessageAttributes = mergeMessageAttributes\n        self.mergeLocalMessageAttributes = mergeLocalMessageAttributes\n')
    if path == 'submodules/TelegramCore/BUILD':
        deps = local[local.index('sgdeps = ['):local.index('swift_library(\n')]
        s = R(s, 'swift_library(\n    name = "TelegramCore",', deps + 'swift_library(\n    name = "TelegramCore",')
        s = R(s, '    srcs = glob(\n', '    srcs = sgsrc + glob(\n')
        return R(s, '    deps = [\n        "//submodules/TelegramCore/SyncCore:LeanSyncCoreC",', '    deps = sgdeps + [\n        "//submodules/TelegramCore/SyncCore:LeanSyncCoreC",')
    if name == 'ChatHistoryPreloadManager.swift':
        s = R(s, 'self.canPreloadHistoryDisposable = (networkState\n', 'self.canPreloadHistoryDisposable = (combineLatest(networkState\n')
        return R(s, '        }\n        |> distinctUntilChanged\n        |> deliverOn(self.queue)).start(next: { [weak self] value in', '        }, ayuGramBackgroundLeanSignal())\n        |> map { isOnline, isLean -> Bool in\n            return isOnline && !isLean\n        }\n        |> distinctUntilChanged\n        |> deliverOn(self.queue)).start(next: { [weak self] value in')
    if name == 'ManagedSynchronizePeerReadStates.swift':
        # Upstream now implements a stronger retry backoff and owns the new core path.
        assert 'readStateRetryDelay(failures: failures)' in s
        return s
    if name == 'SyncCore_StandaloneAccountTransaction.swift':
        return R(s, '        displaySavedMessagesAsTopicListPreferencesKey: PreferencesKeys.displaySavedChatsAsTopics(),\n', '        displaySavedMessagesAsTopicListPreferencesKey: PreferencesKeys.displaySavedChatsAsTopics(),\n        mergeLocalMessageAttributes: ayuMergeLocalEmojiAttributes,\n')
    if name in ('TelegramEngineAgent.swift', 'TelegramEngineFeed.swift'):
        # The only local delta is a documentation link; preserve upstream API changes.
        return s.replace('submodules/TelegramApi/CLAUDE.md', 'submodules/TelegramApi/notes')
    if name == 'ChatEmptyNode.swift':
        s = R(s, 'import Foundation\n', 'import Foundation\nimport SGSimpleSettings\n')
        s = R(s, '            } else {\n                sticker = chatEmptyNodeGreetingSticker', '            } else if AyuGramSettings.shared.extra.disableGreetingSticker {\n                sticker = .single(nil)\n            } else {\n                sticker = chatEmptyNodeGreetingSticker')
        return R(s, '                    strongSelf.stickerNode.updateLayout(item: item, size: stickerSize, isVisible: true, synchronousLoads: true)', '                    strongSelf.stickerNode.playsWithoutLooping = true\n                    strongSelf.stickerNode.updateLayout(item: item, size: stickerSize, isVisible: true, synchronousLoads: true)')
    if path.endswith('/ChatTextInputPanelNode/BUILD'):
        return R(s, '        "//submodules/TelegramUI/Components/AgentConnectScreen",', '        "//Swiftgram/SGSimpleSettings:SGSimpleSettings",\n        "//Swiftgram/SGInputToolbar:SGInputToolbar",\n        "//submodules/TelegramUI/Components/AgentConnectScreen",')
    if name == 'HorizontalTabsComponent.swift':
        s = local
        s = R(s, '    public let liftWhileSwitching: Bool\n', '    public let liftWhileSwitching: Bool\n    public let tintsTitles: Bool\n')
        s = R(s, '        liftWhileSwitching: Bool = true\n', '        liftWhileSwitching: Bool = true,\n        tintsTitles: Bool = false\n')
        s = R(s, '        self.liftWhileSwitching = liftWhileSwitching\n', '        self.liftWhileSwitching = liftWhileSwitching\n        self.tintsTitles = tintsTitles\n')
        s = R(s, '        if lhs.liftWhileSwitching != rhs.liftWhileSwitching {\n            return false\n        }', '        if lhs.liftWhileSwitching != rhs.liftWhileSwitching || lhs.tintsTitles != rhs.tintsTitles {\n            return false\n        }')
        s = R(s, '                        editing: itemEditing\n', '                        editing: itemEditing,\n                        tintsTitles: component.tintsTitles\n', 2)
        s = R(s, '    let editing: Editing?\n', '    let editing: Editing?\n    let tintsTitles: Bool\n')
        s = R(s, 'isSelected: Bool, editing: Editing?) {', 'isSelected: Bool, editing: Editing?, tintsTitles: Bool) {')
        s = R(s, '        self.editing = editing\n', '        self.editing = editing\n        self.tintsTitles = tintsTitles\n')
        s = R(s, '    static func ==(lhs: ItemComponent, rhs: ItemComponent) -> Bool {\n', '    static func ==(lhs: ItemComponent, rhs: ItemComponent) -> Bool {\n        if lhs.tintsTitles != rhs.tintsTitles {\n            return false\n        }\n')
        s = R(s, '                titleContentSize = titleContent.update(\n                    transition: .immediate,', '                titleContentSize = titleContent.update(\n                    transition: component.tintsTitles ? transition : .immediate,')
        return R(s, '                        text: .plain(titleString),\n                        displaysAsynchronously: false\n', '                        text: .plain(titleString),\n                        displaysAsynchronously: false,\n                        tintColors: component.tintsTitles ? [titleColor] : nil\n')
    if name == 'NavigationExpansionRendererImpl.swift':
        # The upstream version explicitly supports source-only labels, fixes the
        # descending-range trap, and keeps labels available for fade-out.
        assert 'sourceLoan.labels.count ..< max(sourceLoan.labels.count, destinationLoan.labels.count)' in s
        # Retain a bounds check when animating per-frame labels, if the loop still exists.
        old = '        for (index, host) in self.labelHosts.enumerated() {\n            let labels = frames.map { $0.labels[index] }'
        if old in s:
            s = R(s, old, '        for (index, host) in self.labelHosts.enumerated() where frames.allSatisfy({ index < $0.labels.count }) {\n            let labels = frames.map { $0.labels[index] }')
        return s
    if name == 'PeerInfoNavigationButtons.swift':
        s = R(s, '    public var isOwnStories = false\n', '    public var isOwnStories = false\n    public var sgShowsBackInSettings = false\n')
        s = R(s, '        normal.left.append(.qrCode)\n', '        normal.left.append(.qrCode)\n        if flags.sgShowsBackInSettings {\n            normal.left.append(.back)\n        }\n')
        return R(s, 'glassStyle: base.glassStyle, glassTintColor: glassTintColor)', 'glassStyle: base.glassStyle, glassTintColor: glassTintColor, backgroundColor: .clear, opaqueBackgroundColor: base.opaqueBackgroundColor, enableBackgroundBlur: base.enableBackgroundBlur, separatorColor: .clear, badgeStrokeColor: base.badgeStrokeColor)')
    if path.endswith('/PeerInfoVisualMediaPaneNode/BUILD'):
        return R(s, '        "//submodules/TelegramUI/Components/MediaGrid",\n', '        "//submodules/TelegramUI/Components/MediaGrid",\n        "//Swiftgram/AyuGramProfileExtras:AyuGramProfileExtras",\n        "//Swiftgram/SGSimpleSettings:SGSimpleSettings",\n        "//Swiftgram/SGStrings:SGStrings",\n')
    if name == 'PeerSelectionController.swift':
        s = R(s, '    private let context: AccountContext\n', '    private let context: AccountContext\n    private let forceHideNames: Bool\n')
        s = R(s, '        self.context = params.context\n', '        self.context = params.context\n        self.forceHideNames = params.forceHideNames\n')
        return R(s, '        self.displayNode = PeerSelectionControllerNode(\n            context: self.context,\n', '        self.displayNode = PeerSelectionControllerNode(\n            context: self.context,\n            forceHideNames: self.forceHideNames,\n')
    if name == 'MediaManager.swift':
        s = R(s, '                if let musicMediaPlayer = self.musicMediaPlayer {\n', '                if let musicMediaPlayer = self.musicMediaPlayer {\n                    self.ayuMusicAudioLevelValue.set(.single(musicMediaPlayer.audioLevel))\n')
        s = R(s, '                    self.musicMediaPlayerStateValue.set(.single(nil))\n', '                    self.musicMediaPlayerStateValue.set(.single(nil))\n                    self.ayuMusicAudioLevelValue.set(.single(Signal<Float, NoError>.never()))\n')
        a = local.index('    private let ayuMusicAudioLevelValue')
        b = local.index('    private let globalMediaPlayerStateValue', a)
        return R(s, '    private let globalMediaPlayerStateValue', local[a:b] + '    private let globalMediaPlayerStateValue')
    if name == 'SharedWakeupManager.swift':
        s = R(s, 'import TelegramPresentationData\n', 'import TelegramPresentationData\nimport SGSimpleSettings\n')
        a = local.index('    private var ayuKeepAlive:')
        b = local.index('    private var activeExplicitExtensionTimer:', a)
        s = R(s, '    private var activeExplicitExtensionTimer:', local[a:b] + '    private var activeExplicitExtensionTimer:')
        a = local.index('        self.ayuKeepAlive = AyuGramKeepAlive(')
        b = local.index('        self.accountSettingsDisposable = ', a)
        s = R(s, '        #if !targetEnvironment(macCatalyst)\n        self.accountSettingsDisposable = ', local[a:b] + '        #if !targetEnvironment(macCatalyst)\n        self.accountSettingsDisposable = ')
        s = R(s, '            strongSelf.inForeground = value\n', '            strongSelf.inForeground = value\n            AyuGramBackgroundLean.update(isActive: !value)\n            strongSelf.ayuKeepAlive?.update(inForeground: value)\n')
        s = R(s, '            strongSelf.hasActiveAudioSession = value\n', '            strongSelf.hasActiveAudioSession = value\n            strongSelf.ayuKeepAlive?.update(telegramAudioActive: value)\n')
        s = R(s, '        self.hasActiveAudioSessionDisposable?.dispose()\n', '        self.hasActiveAudioSessionDisposable?.dispose()\n        self.ayuNotifierDisposable?.dispose()\n')
        s = R(s, 'if self.inForeground || self.hasActiveAudioSession || hasActiveCalls {', 'if self.inForeground || self.hasActiveAudioSession || hasActiveCalls || self.ayuKeepAliveActive {')
        s = R(s, '|| self.silenceAudioRenderer != nil {\n            Logger.shared.log("Wakeup", "enableBeginTransactions: true (active)")', '|| self.silenceAudioRenderer != nil || self.ayuKeepAliveActive {\n            Logger.shared.log("Wakeup", "enableBeginTransactions: true (active)")')
        return R(s, 'if (self.inForeground && primary) || !tasks.isEmpty || (self.activeExplicitExtensionTimer != nil && primary) {', 'if self.inForeground || !tasks.isEmpty || (self.activeExplicitExtensionTimer != nil && primary) || self.ayuKeepAliveActive {')
    raise ValueError(f'No reviewed resolution for {path}')


# Third review batch. Keep the upstream's new tab navigation, accessibility,
# camera handoff and promotion storage paths instead of reverting whole files.
REVIEWED.update({
    'submodules/ContactListUI/Sources/ContactsController.swift': ('6d03fc268d3','73f7d43be9e'),
    'submodules/TabBarUI/Sources/TabBarController.swift': ('a4ea11eb192','ff6ddbf6b84'),
    'submodules/TelegramCore/Sources/State/ManagedProxyInfoUpdates.swift': ('91c91f6f097','4921821967f'),
    'submodules/TelegramUI/Components/GlassBackgroundComponent/Sources/GlassBackgroundComponent.swift': ('f1d16eba958','5ebf3511802'),
    'submodules/MediaPickerUI/Sources/MediaPickerScreen.swift': ('16a1ea2e68f','9b8d11dcb76'),
})
_previous_transform = transform


def transform(path, local, upstream):
    R = replace
    name = PurePosixPath(path).name
    s = upstream
    if name == 'ContactsController.swift':
        # The new mode is immutable; retain the old property as a compatibility
        # marker for existing Swiftgram call sites until root migration.
        return R(s, '    let mode: ContactsControllerMode\n', '    let mode: ContactsControllerMode\n    public var isTab = false\n')
    if name == 'TabBarController.swift':
        s = R(s, '                        updatedLayout.intrinsicInsets.bottom = tabBarHeight\n', '                        if let legacyHeight = strongSelf.tabBarControllerNode.legacyTabBarHeight(layout: validLayout) {\n                            tabBarHeight = legacyHeight\n                        }\n                        updatedLayout.intrinsicInsets.bottom = tabBarHeight\n')
        s = R(s, '    public func updateBackgroundAlpha(_ alpha: CGFloat, transition: ContainedViewLayoutTransition) {\n', '    public func updateBackgroundAlpha(_ alpha: CGFloat, transition: ContainedViewLayoutTransition) {\n        self.tabBarControllerNode.updateLegacyBackgroundAlpha(alpha, transition: transition)\n')
        s = R(s, '        currentController.displayNode.recursivelyEnsureDisplaySynchronously(true)\n', '        if !AyuGramRenderGate.isSuspended {\n            currentController.displayNode.recursivelyEnsureDisplaySynchronously(true)\n        }\n')
        s = R(s, '        controller.displayNode.recursivelyEnsureDisplaySynchronously(true)\n', '        if !AyuGramRenderGate.isSuspended {\n            controller.displayNode.recursivelyEnsureDisplaySynchronously(true)\n        }\n')
        s = R(s, '    override open var showsBottomTabBar: Bool {\n', '    override open var showsBottomTabBar: Bool {\n        if AyuLegacyUI.isEnabled {\n            return false\n        }\n')
        return R(s, '            if !self.tabBarControllerNode.tabBarHidden && self.tabBarControllerNode.sidePlacement(for: layout) == nil {\n                updatedLayout.intrinsicInsets.bottom = tabBarHeight', '            if let legacyHeight = self.tabBarControllerNode.legacyTabBarHeight(layout: updatedLayout) {\n                tabBarHeight = legacyHeight\n            }\n            if !self.tabBarControllerNode.tabBarHidden && self.tabBarControllerNode.sidePlacement(for: layout) == nil {\n                updatedLayout.intrinsicInsets.bottom = tabBarHeight')
    if name == 'ManagedProxyInfoUpdates.swift':
        s = R(s, 'import MtProtoKit\n', 'import MtProtoKit\nimport SGSimpleSettings\n')
        s = R(s, '        if let kind, let peer, let parsedPeer = transaction.getPeer(peer.peerId) {', '        let disableAds = AyuGramSettings.shared.extra.disableAds\n        if !disableAds, let kind, let peer, let parsedPeer = transaction.getPeer(peer.peerId) {')
        s = R(s, '        if let customPendingSuggestion {\n', '        if !disableAds, let customPendingSuggestion {\n')
        return R(s, '            legacyItems: pendingSuggestions,\n', '            legacyItems: disableAds ? pendingSuggestions.filter { !["PREMIUM_UPGRADE", "PREMIUM_ANNUAL", "PREMIUM_CHRISTMAS"].contains($0) } : pendingSuggestions,\n')
    if name == 'GlassBackgroundComponent.swift':
        s = R(s, '    public static var useCustomGlassImpl: Bool = false\n', '    public static var useCustomGlassImpl: Bool = AyuLegacyUI.isEnabled\n    public static var useFlatImpl: Bool = AyuLegacyUI.isEnabled\n    public var hidesBackgroundInLegacyUI: Bool = false\n')
        s = R(s, 'if #available(iOS 26.0, *), !GlassBackgroundView.useCustomGlassImpl {', 'if #available(iOS 26.0, *), !GlassBackgroundView.useCustomGlassImpl, !AyuLegacyUI.isEnabled {', 3)
        s = R(s, '    func update(size: CGSize, shape: Shape, isDark: Bool, tintColor: TintColor, isInteractive: Bool = false, isVisible: Bool = true, transition: ComponentTransition) {\n', '    func update(size: CGSize, shape: Shape, isDark: Bool, tintColor: TintColor, isInteractive: Bool = false, isVisible: Bool = true, transition: ComponentTransition) {\n        let isVisible = isVisible && !(self.hidesBackgroundInLegacyUI && AyuLegacyUI.isEnabled)\n')
        s = R(s, 'glassHighlightRecognizer.isEnabled = isInteractive\n', 'glassHighlightRecognizer.isEnabled = isInteractive && !AyuLegacyUI.isEnabled\n')
        # Preserve the new shadow cache outside legacy mode.
        a = s.index('                // The shadow image depends on the shape')
        b = s.index('                transition.setAlpha(view: shadowView, alpha: isVisible', a)
        shadow = s[a:b]
        s = s[:a] + '                if AyuLegacyUI.isEnabled {\n                    shadowView.image = nil\n                    self.shadowImageShape = nil\n                } else {\n' + ''.join('    ' + line if line.strip() else line for line in shadow.splitlines(keepends=True)) + '                }\n' + s[b:]
        s = R(s, 'fillColor = UIColor(white: 1.0, alpha: 1.0).mixedWith(.black, alpha: 1.0 - 0.11).withAlphaComponent(0.85)', 'fillColor = UIColor(white: 1.0, alpha: 1.0).mixedWith(.black, alpha: 1.0 - 0.11).withAlphaComponent(GlassBackgroundView.useFlatImpl ? 0.92 : 0.85)')
        s = R(s, 'fillColor = UIColor(white: 1.0, alpha: 0.7)', 'fillColor = UIColor(white: 1.0, alpha: GlassBackgroundView.useFlatImpl ? 0.88 : 0.7)')
        for anchor in ('        size.width += inset * 2.0\n        size.height += inset * 2.0\n        \n', '        let size = metrics.imageSize\n        let innerRect = metrics.innerRect\n\n'):
            a = local.index(anchor) + len(anchor)
            assert local.startswith('        if GlassBackgroundView.useFlatImpl {',a)
            b = local.index('        }\n\n        return UIGraphicsImageRenderer',a) + len('        }\n\n')
            s = R(s, anchor + '        return UIGraphicsImageRenderer', anchor + local[a:b] + '        return UIGraphicsImageRenderer')
        s = R(s, '    public let normalContentView: UIView\n', '    public let normalContentView: UIView\n    public var hidesGlassInLegacyUI: Bool = false\n')
        return R(s, '        var normalParams = NormalParams(size: size, cornerRadius: cornerRadius, isDark: isDark, tintColor: tintColor, isInteractive: isInteractive, isVisible: isVisible)', '        let isVisible = isVisible && !(self.hidesGlassInLegacyUI && AyuLegacyUI.isEnabled)\n        var normalParams = NormalParams(size: size, cornerRadius: cornerRadius, isDark: isDark, tintColor: tintColor, isInteractive: isInteractive, isVisible: isVisible)')
    if name == 'MediaPickerScreen.swift':
        s = R(s, 'import Foundation\n', 'import SGSimpleSettings\nimport Foundation\n')
        s = R(s, '    public var getCurrentSendMessageContextMediaPreview: (() -> ChatSendMessageContextScreenMediaPreview?)? = nil\n', '    public var getCurrentSendMessageContextMediaPreview: (() -> ChatSendMessageContextScreenMediaPreview?)? = nil\n    public var ayuSendAsRoundVideo: (title: String, action: (PHAsset) -> Void)?\n')
        s = R(s, 'let cameraCellBranch = mediaPickerCameraCellBranch(', 'let cameraCellBranch: MediaPickerCameraCellBranch = SGSimpleSettings.shared.disableGalleryCamera ? .none : mediaPickerCameraCellBranch(')
        s = R(s, 'let enableAnimations = self.controller?.context.sharedContext.energyUsageSettings.fullTranslucency ?? true', 'let enableAnimations = (self.controller?.context.sharedContext.energyUsageSettings.fullTranslucency ?? true) && !SGSimpleSettings.shared.disableGalleryCameraPreview')
        s = R(s, 'let enableAnimations = controller.context.sharedContext.energyUsageSettings.fullTranslucency\n                self.modernCameraHasLivePreview', 'let enableAnimations = controller.context.sharedContext.energyUsageSettings.fullTranslucency && !SGSimpleSettings.shared.disableGalleryCameraPreview\n                self.modernCameraHasLivePreview')
        s = R(s, '                if isCameraActive {\n                    cameraView.resumePreview()', '                if isCameraActive && !SGSimpleSettings.shared.disableGalleryCameraPreview {\n                    cameraView.resumePreview()')
        s = R(s, '                } else if isCameraActive {\n                    cameraView.isEnabled = true\n                    camera.startCapture()', '                } else if isCameraActive && !SGSimpleSettings.shared.disableGalleryCameraPreview {\n                    cameraView.isEnabled = true\n                    camera.startCapture()')
        s = R(s, '                self?.controller?.editCover(dimensions, completion)\n            })', '                self?.controller?.editCover(dimensions, completion)\n            }, ayuSendAsRoundVideo: controller.subjectIsFile ? nil : controller.ayuSendAsRoundVideo)')
        s = R(s, '            }, editCover: { _, _ in\n                \n            })', '            }, editCover: { _, _ in\n                \n            }, ayuSendAsRoundVideo: controller.subjectIsFile ? nil : controller.ayuSendAsRoundVideo)')
        s = R(s, '            let getCaptionPanelView = controller.getCaptionPanelView\n            let parameters = ChatMediaGalleryParameters(', '            let getCaptionPanelView = controller.getCaptionPanelView\n            let sendAsRoundVideo: (title: String, action: (PHAsset) -> Void)? = isFilePreview || isPassport || controller.isScheduledMessages ? nil : controller.ayuSendAsRoundVideo\n            let parameters = ChatMediaGalleryParameters(')
        s = R(s, '                isCropOnly: isPassport\n', '                isCropOnly: isPassport,\n                sendAsRoundVideo: sendAsRoundVideo\n')
        s = R(s, '        self.context = context\n        self.routesFilePicker', '        let style: Style = AyuLegacyUI.isEnabled ? .legacy : style\n        self.context = context\n        self.routesFilePicker')
        a = local.index('    var ayuSendAsRoundVideo: (title: String, action: () -> Void)?')
        b = local.index('    var selectionCount:', a)
        return R(s, '    var selectionCount: Signal<Int, NoError> {\n', local[a:b] + '    var selectionCount: Signal<Int, NoError> {\n')
    return _previous_transform(path, local, upstream)


# Fourth review: sync-core migration. Apply the existing local preferences
# at the shared old/new request boundary, not just the old scheduler.
REVIEWED.update({
    'submodules/TelegramCore/Sources/State/ManagedSynchronizeConsumeMessageContentsOperations.swift': ('050478cf7dd','8709b8cd90b'),
    'submodules/TelegramCore/Sources/State/ManagedSynchronizeViewStoriesOperations.swift': ('588674f9c22','342fef3208e'),
    'submodules/TelegramCore/Sources/TelegramEngine/Messages/ReplyThreadHistory.swift': ('55e2f6dd358','c4251b94faf'),
    'submodules/TelegramCore/Sources/State/ManagedSynchronizePinnedChatsOperations.swift': ('8e020236678','02997efcd83'),
    'submodules/TelegramCore/Sources/State/Sync/StateReplay+ChatList.swift': ('06a5bdc9b1f','8b053bf9e8a'),
})
_batch_three_transform = transform


def transform(path, local, upstream):
    R = replace
    name = PurePosixPath(path).name
    s = upstream
    if name == 'ManagedSynchronizeConsumeMessageContentsOperations.swift':
        s = R(s, 'import Foundation\n', 'import SGSimpleSettings\nimport Foundation\n')
        signature = 'private func synchronizeConsumeMessageContents(transaction: Transaction, network: Network, stateManager: AccountStateManager, peerId: PeerId, operation: SynchronizeConsumeMessageContentsOperation, once: SyncCoreOutboxAttempt? = nil) -> Signal<Void, NoError> {\n'
        # Both schedulers now call this function. Do not fork the retry code.
        return R(s, signature, signature + '    guard !AyuGramSettings.shared.snapshot.suppressRead else { return .complete() }\n')
    if name == 'ManagedSynchronizeViewStoriesOperations.swift':
        s = R(s, 'import Foundation\n', 'import SGSimpleSettings\nimport Foundation\n')
        signature = 'private func pushStoriesAreSeen(postbox: Postbox, network: Network, stateManager: AccountStateManager, peer: Peer, operation: SynchronizeViewStoriesOperation, once: SyncCoreOutboxAttempt? = nil) -> Signal<Void, NoError> {\n'
        return R(s, signature, signature + '    guard !AyuGramSettings.shared.snapshot.suppressStoryViews else { return .complete() }\n')
    if name == 'ReplyThreadHistory.swift':
        s = R(s, 'import Foundation\n', 'import SGSimpleSettings\nimport Foundation\n')
        # 13.5 moves the actual network read to a persisted outbox. Honor
        # the preference before enqueueing, while still updating local counts.
        s = R(s, '            if inputPeer != nil {\n                // Kept until the server has it', '            if inputPeer != nil && !AyuGramSettings.shared.snapshot.suppressRead {\n                // Kept until the server has it')
        return R(s, '            // The read itself is queued above and pushed by', '            guard !AyuGramSettings.shared.snapshot.suppressRead else {\n                strongSelf.readDisposable.set(nil)\n                return\n            }\n            // The read itself is queued above and pushed by')
    if name == 'ManagedSynchronizePinnedChatsOperations.swift':
        signature = 'private func synchronizePinnedChats(transaction: Transaction, postbox: Postbox, network: Network, accountPeerId: PeerId, stateManager: AccountStateManager, groupId: PeerGroupId, operation: SynchronizePinnedChatsOperation, once: SyncCoreOutboxAttempt? = nil) -> Signal<Void, NoError> {\n'
        s = R(s, signature, signature + '    if groupId == .root, transaction.ayuHasLocalRootPins { return .complete() }\n')
        return R(s, 'transaction.setPinnedItemIds(groupId: groupId, itemIds: resultingItemIds)', 'transaction.setPinnedItemIds(groupId: groupId, itemIds: resultingItemIds, fromServer: true)')
    if name == 'StateReplay+ChatList.swift':
        s = R(s, 'transaction.setPinnedItemIds(groupId: groupId, itemIds: currentItemIds)', 'transaction.setPinnedItemIds(groupId: groupId, itemIds: currentItemIds, fromServer: true)', 2)
        # Keep the upstream epoch guard and reconciliation of queued writes.
        # Only the existing local-only root pin preference overrides it.
        s = R(s, '                    setServerPinnedItemIds(transaction: transaction, groupId: groupId, server: itemIds, since: finalState.state.pinnedItemsWriteMark)', '                    if groupId != .root || !transaction.ayuHasLocalRootPins {\n                        setServerPinnedItemIds(transaction: transaction, groupId: groupId, server: itemIds, since: finalState.state.pinnedItemsWriteMark)\n                    }')
        return s
    return _batch_three_transform(path, local, upstream)


# Fifth review: keep Telegram's page-age/counter reconciliation and reapply
# the fork's local-only root pins, mention adjustment and folder visibility.
REVIEWED.update({
    'submodules/TelegramCore/Sources/State/Holes.swift': ('04d36ca6756','855eb22c073'),
    'submodules/TelegramCore/Sources/TelegramEngine/Peers/ChatListFiltering.swift': ('87c6d83ba8d','5397b6a625c'),
})
_batch_four_transform = transform


def transform(path, local, upstream):
    R = replace
    s = upstream
    if path == 'submodules/TelegramCore/Sources/State/Holes.swift':
        old = '        setServerPinnedItemIds(transaction: transaction, groupId: groupId, server: replacePinnedItemIds.map(PinnedItemId.peer), since: pinnedWriteMark)'
        s = R(s, old, '        if groupId != .root || !transaction.ayuHasLocalRootPins {\n    ' + old + '\n        }')
        return R(s, 'counterKind: .mention, topMessageId: summary.range.maxId, count: summary.count, kind: .page', 'counterKind: .mention, topMessageId: summary.range.maxId, count: ayuAdjustedMentionCount(transaction: transaction, peerId: peerId, count: summary.count), kind: .page')
    if path == 'submodules/TelegramCore/Sources/TelegramEngine/Peers/ChatListFiltering.swift':
        s = R(s, 'import Foundation\n', 'import SGSimpleSettings\nimport Foundation\n')
        s = R(s, 'ServerMessageCounters(mentions: unreadMentionsCount, reactions: unreadReactionsCount, pollVotes: unreadPollVoteCount)', 'ServerMessageCounters(mentions: ayuAdjustedMentionCount(transaction: transaction, peerId: peerId, count: unreadMentionsCount), reactions: unreadReactionsCount, pollVotes: unreadPollVoteCount)')
        old = '        return filtersState.filters.filter { filter in\n            if hiddenIds.contains(filter.id) {\n                return false\n            } else {\n                return true\n            }\n        }'
        new = old.replace('return filtersState.filters.filter', 'var filters = filtersState.filters.filter') + '\n        if filters.count > 1 && SGSimpleSettings.shared.allChatsHidden {\n            filters.removeAll { $0 == .allChats }\n        }\n        return filters'
        return R(s, old, new)
    return _batch_four_transform(path, local, upstream)


# Batch six: reviewed contextual transplants and explicit overlapping edits.
# Full-file blob checks in CI and unique anchors make these fail closed.
_BATCH_SIX = {
  "submodules/ChatListUI/Sources/Node/ChatListItem.swift": [
    [
      "import Foundation\nimport UIKit\nimport AsyncDisplayKit",
      "import SGSimpleSettings\nimport Foundation\nimport UIKit\nimport AsyncDisplayKit"
    ],
    [
      "            }\n        }\n    }\n    if canDelete {\n        options.append(ItemListRevealOption(key: RevealOptionKey.delete.rawValue, title: strings.Common_Delete, icon: deleteIcon, color: theme.list.itemDisclosureActions.destructive.fillColor, iconColor: theme.list.itemDisclosureActions.destructive.foregroundColor, textColor: theme.chatList.dateTextColor, isDestructive: true))\n    }\n    if canOpenClose {",
      "            }\n        }\n    }\n    if canDelete && !SGSimpleSettings.shared.disableDeleteChatSwipeOption {\n        options.append(ItemListRevealOption(key: RevealOptionKey.delete.rawValue, title: strings.Common_Delete, icon: deleteIcon, color: theme.list.itemDisclosureActions.destructive.fillColor, iconColor: theme.list.itemDisclosureActions.destructive.foregroundColor, textColor: theme.chatList.dateTextColor, isDestructive: true))\n    }\n    if canOpenClose {"
    ],
    [
      "    var secretIconNode: ASImageNode?\n    var verifiedIconView: ComponentHostView<Empty>?\n    var verifiedIconComponent: EmojiStatusComponent?\n    var credibilityIconView: ComponentHostView<Empty>?\n    var credibilityIconComponent: EmojiStatusComponent?\n    var statusIconView: ComponentHostView<Empty>?",
      "    var secretIconNode: ASImageNode?\n    var verifiedIconView: ComponentHostView<Empty>?\n    var verifiedIconComponent: EmojiStatusComponent?\n    private let ayuOwnerBadge = UIImageView(image: ayuGramOwnerBadgeImage())\n    var credibilityIconView: ComponentHostView<Empty>?\n    var credibilityIconComponent: EmojiStatusComponent?\n    var statusIconView: ComponentHostView<Empty>?"
    ],
    [
      "        } else if case let .groupReference(groupReference) = item.content {\n            storyState = groupReference.storyState\n        }\n        \n        var peer: EnginePeer?\n        var displayAsMessage = false\n        var enablePreview = true",
      "        } else if case let .groupReference(groupReference) = item.content {\n            storyState = groupReference.storyState\n        }\n        // MARK: Swiftgram\n        let sgCompactChatList = SGSimpleSettings.shared.compactChatList\n        let sgCompactMessagePreview = SGCompactMessagePreviewLayout.isEnabled()\n        let sgAvatarScaleDivisor: CGFloat = SGCompactMessagePreviewLayout.avatarScaleDivisor(compactChatList: sgCompactChatList, compactMessagePreview: sgCompactMessagePreview)\n        var peer: EnginePeer?\n        var displayAsMessage = false\n        var enablePreview = true"
    ],
    [
      "                    isForumAvatar = true\n                }\n            }\n            \n            var avatarDiameter = min(60.0, floor(item.presentationData.fontSize.baseDisplaySize * 60.0 / 17.0))\n            \n            if case let .peer(peerData) = item.content, let customMessageListData = peerData.customMessageListData, customMessageListData.commandPrefix != nil {\n                avatarDiameter = 40.0",
      "                    isForumAvatar = true\n                }\n            }\n            // MARK: Swiftgram\n            var avatarDiameter = min(60.0, floor(item.presentationData.fontSize.baseDisplaySize * 60.0 / 17.0)) / sgAvatarScaleDivisor\n            \n            if case let .peer(peerData) = item.content, let customMessageListData = peerData.customMessageListData, customMessageListData.commandPrefix != nil {\n                avatarDiameter = 40.0"
    ],
    [
      "        let currentChatListQuoteSearchResult = self.cachedChatListQuoteSearchResult\n        let currentCustomTextEntities = self.cachedCustomTextEntities\n        \n        return { [weak self] item, params, first, last, firstWithHeader, nextIsPinned, nextHasActiveRevealControls in\n            let titleFont = Font.semibold(floor(item.presentationData.fontSize.itemListBaseFontSize * 16.0 / 17.0))\n            let textFont = Font.regular(floor(item.presentationData.fontSize.itemListBaseFontSize * 15.0 / 17.0))\n            let italicTextFont = Font.italic(floor(item.presentationData.fontSize.itemListBaseFontSize * 15.0 / 17.0))\n            let dateFont = Font.regular(floor(item.presentationData.fontSize.itemListBaseFontSize * 14.0 / 17.0))",
      "        let currentChatListQuoteSearchResult = self.cachedChatListQuoteSearchResult\n        let currentCustomTextEntities = self.cachedCustomTextEntities\n        \n        \n        // MARK: Swiftgram\n        let sgCompactChatList = SGSimpleSettings.shared.compactChatList\n        let sgCompactMessagePreview = SGCompactMessagePreviewLayout.isEnabled()\n        let sgAvatarScaleDivisor: CGFloat = SGCompactMessagePreviewLayout.avatarScaleDivisor(compactChatList: sgCompactChatList, compactMessagePreview: sgCompactMessagePreview)\n        \n        return { [weak self] item, params, first, last, firstWithHeader, nextIsPinned, nextHasActiveRevealControls in\n            let titleFont = Font.medium(floor(item.presentationData.fontSize.itemListBaseFontSize * 16.0 / 17.0))\n            let textFont = Font.regular(floor(item.presentationData.fontSize.itemListBaseFontSize * 15.0 / 17.0))\n            let italicTextFont = Font.italic(floor(item.presentationData.fontSize.itemListBaseFontSize * 15.0 / 17.0))\n            let dateFont = Font.regular(floor(item.presentationData.fontSize.itemListBaseFontSize * 14.0 / 17.0))"
    ],
    [
      "            }\n            \n            let enableChatListPhotos = true\n            \n            // if changed, adjust setupItem accordingly\n            var avatarDiameter = min(60.0, floor(item.presentationData.fontSize.baseDisplaySize * 60.0 / 17.0))\n            let avatarLeftEdgeInset: CGFloat = item.useCommunityViewLayout ? 10.0 : 16.0\n            let avatarLeftInset: CGFloat\n            ",
      "            }\n            \n            let enableChatListPhotos = true\n            // MARK: Swiftgram\n            // if changed, adjust setupItem accordingly\n            var avatarDiameter = min(60.0, floor(item.presentationData.fontSize.baseDisplaySize * 60.0 / 17.0)) / sgAvatarScaleDivisor\n            let avatarLeftEdgeInset: CGFloat = item.useCommunityViewLayout ? 10.0 : 16.0\n            let avatarLeftInset: CGFloat\n            "
    ],
    [
      "                    contentData = .group(peers: groupPeers)\n                    hideAuthor = true\n            }\n            \n            var attributedText: NSAttributedString\n            var hasDraft = false\n            /// What VoiceOver reads in place of the last message while the row shows a draft.",
      "                    contentData = .group(peers: groupPeers)\n                    hideAuthor = true\n            }\n            // MARK: Swiftgram\n            let sgInlineAuthorPrefix = sgCompactMessagePreview && !hideAuthor\n            if sgCompactChatList || sgCompactMessagePreview { hideAuthor = true };\n            var attributedText: NSAttributedString\n            var hasDraft = false\n            /// What VoiceOver reads in place of the last message while the row shows a draft."
    ],
    [
      "                    }\n                }\n            }\n            \n            // The side list's topic rows name the author before the preview, as in the design, not on a line above.\n            var sideListInlineAuthor = false",
      "                    }\n                }\n            }\n            // MARK: Swiftgram\n            if sgCompactChatList || sgInlineAuthorPrefix { useInlineAuthorPrefix = true };\n            \n            // The side list's topic rows name the author before the preview, as in the design, not on a line above.\n            var sideListInlineAuthor = false"
    ],
    [
      "                statusWidth += dateIconImage.size.width + 4.0\n            }\n            \n            var titleIconsWidth: CGFloat = 0.0\n            if let currentHiddenIconImage = currentHiddenIconImage {\n                if titleIconsWidth.isZero {\n                    titleIconsWidth += 4.0",
      "                statusWidth += dateIconImage.size.width + 4.0\n            }\n            \n            var ayuBadge: String?\n            var ayuBadgePeerId: Int64 = 0\n            if case let .chat(itemPeer) = contentPeer, let peer = itemPeer.chatOrMonoforumMainPeer {\n                ayuBadgePeerId = peer.id.namespace == Namespaces.Peer.CloudUser ? peer.id.toInt64() : 0\n                ayuBadge = AyuGramClientBadges.shared.badge(peerId: ayuBadgePeerId, username: peer.addressName)\n            }\n            let ayuOwner = ayuBadge != nil\n            let ayuBadgeKind = ayuBadge\n            let ayuBadgeKindPeerId = ayuBadgePeerId\n            var titleIconsWidth: CGFloat = ayuOwner ? 22 : 0\n            if let currentHiddenIconImage = currentHiddenIconImage {\n                if titleIconsWidth.isZero {\n                    titleIconsWidth += 4.0"
    ],
    [
      "                                if let color = emojiStatus.color {\n                                    currentStatusIconParticleColor = UIColor(rgb: UInt32(bitPattern: color))\n                                }\n                            } else if peer.isPremium && !premiumConfiguration.isPremiumDisabled {\n                                currentCredibilityIconContent = .premium(color: item.presentationData.theme.list.itemAccentColor)\n                            }\n                            ",
      "                                if let color = emojiStatus.color {\n                                    currentStatusIconParticleColor = UIColor(rgb: UInt32(bitPattern: color))\n                                }\n                            } else if (peer.isPremium) && !premiumConfiguration.isPremiumDisabled {\n                                currentCredibilityIconContent = .premium(color: item.presentationData.theme.list.itemAccentColor)\n                            }\n                            "
    ],
    [
      "                        if let color = emojiStatus.color {\n                            currentStatusIconParticleColor = UIColor(rgb: UInt32(bitPattern: color))\n                        }\n                    } else if peer.isPremium && !premiumConfiguration.isPremiumDisabled {\n                        currentCredibilityIconContent = .premium(color: item.presentationData.theme.list.itemAccentColor)\n                    }\n                    ",
      "                        if let color = emojiStatus.color {\n                            currentStatusIconParticleColor = UIColor(rgb: UInt32(bitPattern: color))\n                        }\n                    } else if (peer.isPremium) && !premiumConfiguration.isPremiumDisabled {\n                        currentCredibilityIconContent = .premium(color: item.presentationData.theme.list.itemAccentColor)\n                    }\n                    "
    ],
    [
      "            let maxTitleLines: Int\n            switch item.index {\n            case .forum:\n                maxTitleLines = 2\n            case .chatList:\n                maxTitleLines = 1\n            }",
      "            let maxTitleLines: Int\n            switch item.index {\n            case .forum:\n                // MARK: Swiftgram\n                if sgCompactChatList { maxTitleLines = 1 } else {\n                maxTitleLines = 2\n                }\n            case .chatList:\n                maxTitleLines = 1\n            }"
    ],
    [
      "                                peerRevealOptions = [\n                                    ItemListRevealOption(key: RevealOptionKey.hidePsa.rawValue, title: item.presentationData.strings.ChatList_HideAction, icon: deleteIcon, color: item.presentationData.theme.list.itemDisclosureActions.inactive.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.neutral1.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor)\n                                ]\n                                peerLeftRevealOptions = []\n                            } else if case let .peer(peerData) = item.content, let customMessageListData = peerData.customMessageListData {\n                                peerLeftRevealOptions = []",
      "                                peerRevealOptions = [\n                                    ItemListRevealOption(key: RevealOptionKey.hidePsa.rawValue, title: item.presentationData.strings.ChatList_HideAction, icon: deleteIcon, color: item.presentationData.theme.list.itemDisclosureActions.inactive.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.neutral1.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor)\n                                ]\n                                // MARK: Swiftgram\n                                if SGSimpleSettings.shared.disableDeleteChatSwipeOption { peerRevealOptions.removeLast() }\n                                peerLeftRevealOptions = []\n                            } else if case let .peer(peerData) = item.content, let customMessageListData = peerData.customMessageListData {\n                                peerLeftRevealOptions = []"
    ],
    [
      "                                        ItemListRevealOption(key: RevealOptionKey.edit.rawValue, title: item.presentationData.strings.ChatList_ItemMenuEdit, icon: .none, color: item.presentationData.theme.list.itemDisclosureActions.neutral2.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.neutral2.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor),\n                                        ItemListRevealOption(key: RevealOptionKey.delete.rawValue, title: item.presentationData.strings.ChatList_ItemMenuDelete, icon: .none, color: item.presentationData.theme.list.itemDisclosureActions.destructive.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.destructive.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor, isDestructive: true)\n                                    ]\n                                } else {\n                                    peerRevealOptions = []\n                                }",
      "                                        ItemListRevealOption(key: RevealOptionKey.edit.rawValue, title: item.presentationData.strings.ChatList_ItemMenuEdit, icon: .none, color: item.presentationData.theme.list.itemDisclosureActions.neutral2.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.neutral2.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor),\n                                        ItemListRevealOption(key: RevealOptionKey.delete.rawValue, title: item.presentationData.strings.ChatList_ItemMenuDelete, icon: .none, color: item.presentationData.theme.list.itemDisclosureActions.destructive.fillColor, iconColor: item.presentationData.theme.list.itemDisclosureActions.destructive.foregroundColor, textColor: item.presentationData.theme.chatList.dateTextColor, isDestructive: true)\n                                    ]\n                                    // MARK: Swiftgram\n                                    if SGSimpleSettings.shared.disableDeleteChatSwipeOption { peerRevealOptions.removeLast() }\n                                } else {\n                                    peerRevealOptions = []\n                                }"
    ],
    [
      "                peerRevealOptions = []\n                peerLeftRevealOptions = []\n            }\n            \n            let (onlineLayout, onlineApply) = onlineLayout(online, onlineIsVoiceChat)\n            var animateContent = false",
      "                peerRevealOptions = []\n                peerLeftRevealOptions = []\n            }\n            // MARK: Swiftgram\n            if sgCompactChatList {\n                peerRevealOptions = peerRevealOptions.map { option in\n                    ItemListRevealOption(key: option.key, title: option.title, icon: .none, color: option.color, iconColor: option.iconColor, textColor: option.textColor)\n                }\n                peerLeftRevealOptions = peerLeftRevealOptions.map { option in\n                    ItemListRevealOption(key: option.key, title: option.title, icon: .none, color: option.color, iconColor: option.iconColor, textColor: option.textColor)\n                }\n            }\n            //\n            \n            let (onlineLayout, onlineApply) = onlineLayout(online, onlineIsVoiceChat)\n            var animateContent = false"
    ],
    [
      "                itemHeight += titleSpacing\n                itemHeight += authorSpacing\n            }\n                        \n            // A side-list row centers its title and preview between the paddings.\n            let sideListContentOffset: CGFloat = (item.isSideListCompactPeerRow || (item.interaction.isSideListMode && item.interaction.isInlineMode)) ? 4.0 : 0.0\n            let rawContentRect = CGRect(origin: CGPoint(x: 2.0, y: layoutOffset + floor(item.presentationData.fontSize.itemListBaseFontSize * 8.0 / 17.0) + sideListContentOffset), size: CGSize(width: rawContentWidth, height: itemHeight - 12.0 - 9.0))",
      "                itemHeight += titleSpacing\n                itemHeight += authorSpacing\n            }\n            // MARK: Swiftgram\n            itemHeight = itemHeight / (sgCompactChatList ? 1.5 : 1.0)\n            // A side-list row centers its title and preview between the paddings.\n            let sideListContentOffset: CGFloat = (item.isSideListCompactPeerRow || (item.interaction.isSideListMode && item.interaction.isInlineMode)) ? 4.0 : 0.0\n            let rawContentRect = CGRect(origin: CGPoint(x: 2.0, y: layoutOffset + floor(item.presentationData.fontSize.itemListBaseFontSize * 8.0 / 17.0) + sideListContentOffset), size: CGSize(width: rawContentWidth, height: itemHeight - 12.0 - 9.0))"
    ],
    [
      "                            strongSelf.badgeNode.layer.shouldRasterize = true\n                        }\n                    }\n                    \n                    if currentMentionBadgeImage != nil || currentBadgeBackgroundImage != nil {\n                        let badgeFrame = CGRect(x: nextBadgeX - mentionBadgeLayout.width, y: contentRect.maxY - mentionBadgeLayout.height + rightAccessoryVerticalOffset, width: mentionBadgeLayout.width, height: mentionBadgeLayout.height)\n                        \n                        transition.updateFrame(node: strongSelf.mentionBadgeNode, frame: badgeFrame)\n                        nextBadgeX -= mentionBadgeLayout.width + 6.0",
      "                            strongSelf.badgeNode.layer.shouldRasterize = true\n                        }\n                    }\n                    if currentMentionBadgeImage != nil || currentBadgeBackgroundImage != nil {\n                        let badgeFrame = CGRect(x: nextBadgeX - mentionBadgeLayout.width, y: contentRect.maxY - mentionBadgeLayout.height + rightAccessoryVerticalOffset + (sgCompactChatList ? 13.0 / sizeFactor : 0.0) - sgCompactMessagePreviewBadgeOffset, width: mentionBadgeLayout.width, height: mentionBadgeLayout.height)\n                        \n                        transition.updateFrame(node: strongSelf.mentionBadgeNode, frame: badgeFrame)\n                        nextBadgeX -= mentionBadgeLayout.width + 6.0"
    ],
    [
      "                        strongSelf.pinnedIconNode.isHidden = false\n                        \n                        let pinnedIconSize = currentPinnedIconImage.size\n                        let pinnedIconFrame = CGRect(x: nextBadgeX - pinnedIconSize.width, y: contentRect.maxY - pinnedIconSize.height + rightAccessoryVerticalOffset, width: pinnedIconSize.width, height: pinnedIconSize.height)\n                        \n                        strongSelf.pinnedIconNode.frame = pinnedIconFrame\n                        nextBadgeX -= pinnedIconSize.width + 6.0",
      "                        strongSelf.pinnedIconNode.isHidden = false\n                        \n                        let pinnedIconSize = currentPinnedIconImage.size\n                        let pinnedIconFrame = CGRect(x: nextBadgeX - pinnedIconSize.width, y: contentRect.maxY - pinnedIconSize.height + rightAccessoryVerticalOffset + (sgCompactChatList ? 13.0 / sizeFactor : 0.0) - sgCompactMessagePreviewBadgeOffset, width: pinnedIconSize.width, height: pinnedIconSize.height)\n                        \n                        strongSelf.pinnedIconNode.frame = pinnedIconFrame\n                        nextBadgeX -= pinnedIconSize.width + 6.0"
    ],
    [
      "                        let actionButtonTopInset = floor(item.presentationData.fontSize.itemListBaseFontSize * 5.0 / 17.0)\n                        let actionButtonBottomInset = floor(item.presentationData.fontSize.itemListBaseFontSize * 4.0 / 17.0)\n                        \n                        let actionButtonSize = CGSize(width: actionButtonTitleNodeLayout.size.width + actionButtonSideInset * 2.0, height: actionButtonTitleNodeLayout.size.height + actionButtonTopInset + actionButtonBottomInset)\n                        var actionButtonFrame = CGRect(x: nextBadgeX - actionButtonSize.width, y: contentRect.minY + floor((contentRect.height - actionButtonSize.height) * 0.5), width: actionButtonSize.width, height: actionButtonSize.height)\n                        actionButtonFrame.origin.y = max(actionButtonFrame.origin.y, dateFrame.maxY + floor(item.presentationData.fontSize.itemListBaseFontSize * 4.0 / 17.0))\n                        actionButtonFrame.origin.y += 4.0",
      "                        let actionButtonTopInset = floor(item.presentationData.fontSize.itemListBaseFontSize * 5.0 / 17.0)\n                        let actionButtonBottomInset = floor(item.presentationData.fontSize.itemListBaseFontSize * 4.0 / 17.0)\n                        \n                        var actionButtonSize = CGSize(width: actionButtonTitleNodeLayout.size.width + actionButtonSideInset * 2.0, height: actionButtonTitleNodeLayout.size.height + actionButtonTopInset + actionButtonBottomInset)\n                        // MARK: Swiftgram\n                        let sgActionButtonScaleDivisor: CGFloat = sgCompactChatList ? 1.5 : 1.0\n                        if sgCompactChatList {\n                            let sgCompactActionButtonSideInset = floor(item.presentationData.fontSize.itemListBaseFontSize * 3.0 / 17.0)\n                            actionButtonSize.width = max(actionButtonSize.width / sgActionButtonScaleDivisor, actionButtonTitleNodeLayout.size.width + sgCompactActionButtonSideInset * 2.0)\n                        } else {\n                            actionButtonSize.width = actionButtonSize.width / sgActionButtonScaleDivisor\n                        }\n                        actionButtonSize.height = actionButtonSize.height / sgActionButtonScaleDivisor\n                        //\n                        var actionButtonFrame = CGRect(x: nextBadgeX - actionButtonSize.width, y: contentRect.minY + floor((contentRect.height - actionButtonSize.height) * 0.5), width: actionButtonSize.width, height: actionButtonSize.height)\n                        actionButtonFrame.origin.y = max(actionButtonFrame.origin.y, dateFrame.maxY + floor(item.presentationData.fontSize.itemListBaseFontSize * 4.0 / 17.0))\n                        actionButtonFrame.origin.y += 4.0"
    ],
    [
      "                        actionButtonNode.isUserInteractionEnabled = true\n                        actionButtonNode.frame = actionButtonFrame\n                        actionButtonBackgroundView.frame = CGRect(origin: CGPoint(), size: actionButtonFrame.size)\n                        actionButtonTitleNode.frame = CGRect(origin: CGPoint(x: floorToScreenPixels((actionButtonFrame.width - actionButtonTitleNodeLayout.size.width) * 0.5), y: actionButtonTopInset), size: actionButtonTitleNodeLayout.size)\n                        if animateActionButtonIn {\n                            actionButtonNode.alpha = 0.0\n                        }",
      "                        actionButtonNode.isUserInteractionEnabled = true\n                        actionButtonNode.frame = actionButtonFrame\n                        actionButtonBackgroundView.frame = CGRect(origin: CGPoint(), size: actionButtonFrame.size)\n                        let sgActionButtonTitleYOffset: CGFloat = sgCompactChatList ? floorToScreenPixels(1.0 * sizeFactor) : 0.0\n                        actionButtonTitleNode.frame = CGRect(origin: CGPoint(x: floorToScreenPixels(max(0.0, (actionButtonFrame.width - actionButtonTitleNodeLayout.size.width) * 0.5)), y: floorToScreenPixels((actionButtonFrame.height - actionButtonTitleNodeLayout.size.height) * 0.5 + sgActionButtonTitleYOffset)), size: actionButtonTitleNodeLayout.size)\n                        if animateActionButtonIn {\n                            actionButtonNode.alpha = 0.0\n                        }"
    ],
    [
      "                        }\n                    }\n                    \n                    var titleOffset: CGFloat = titleLeftOffset\n                    if let currentSecretIconImage = currentSecretIconImage {\n                        let iconNode: ASImageNode",
      "                        }\n                    }\n                    \n                    // MARK: Swiftgram\n                    let sgCompactMessagePreviewVerticalOffset: CGFloat = SGCompactMessagePreviewLayout.textVerticalOffset(sizeFactor: sizeFactor, compactMessagePreview: sgCompactMessagePreview, compactChatList: sgCompactChatList, hasAuthorLine: !authorLayout.height.isZero)\n                    let sgCompactMessagePreviewTitleTextSpacing: CGFloat = SGCompactMessagePreviewLayout.titleTextSpacing(sizeFactor: sizeFactor, compactMessagePreview: sgCompactMessagePreview, compactChatList: sgCompactChatList, hasAuthorLine: !authorLayout.height.isZero)\n                    //\n                    var titleOffset: CGFloat = titleLeftOffset\n                    if let currentSecretIconImage = currentSecretIconImage {\n                        let iconNode: ASImageNode"
    ],
    [
      "                            strongSelf.secretIconNode = iconNode\n                        }\n                        iconNode.image = currentSecretIconImage\n                        transition.updateFrame(node: iconNode, frame: CGRect(origin: CGPoint(x: contentRect.origin.x + titleLeftOffset, y: contentRect.origin.y + floor((titleLayout.size.height - currentSecretIconImage.size.height) / 2.0)), size: currentSecretIconImage.size))\n                        titleOffset += currentSecretIconImage.size.width + 3.0\n                    } else if let secretIconNode = strongSelf.secretIconNode {\n                        strongSelf.secretIconNode = nil",
      "                            strongSelf.secretIconNode = iconNode\n                        }\n                        iconNode.image = currentSecretIconImage\n                        transition.updateFrame(node: iconNode, frame: CGRect(origin: CGPoint(x: contentRect.origin.x + titleLeftOffset, y: contentRect.origin.y + floor((titleLayout.size.height - currentSecretIconImage.size.height) / 2.0) + sgCompactMessagePreviewVerticalOffset), size: currentSecretIconImage.size))\n                        titleOffset += currentSecretIconImage.size.width + 3.0\n                    } else if let secretIconNode = strongSelf.secretIconNode {\n                        strongSelf.secretIconNode = nil"
    ],
    [
      "                    }\n                    \n                    let contentDelta = CGPoint(x: contentRect.origin.x - (strongSelf.titleNode.frame.minX - titleOffset), y: contentRect.origin.y - (strongSelf.titleNode.frame.minY - UIScreenPixel))\n                    let titleFrame = CGRect(origin: CGPoint(x: contentRect.origin.x + titleOffset, y: contentRect.origin.y + UIScreenPixel), size: titleLayout.size)\n                    strongSelf.titleNode.frame = titleFrame\n                    \n                    let authorNodeFrame = CGRect(origin: CGPoint(x: contentRect.origin.x - 1.0, y: contentRect.minY + titleLayout.size.height - 2.0), size: authorLayout)\n                    strongSelf.authorNode.frame = authorNodeFrame\n                    let textNodeFrame = CGRect(origin: CGPoint(x: contentRect.origin.x - 1.0, y: contentRect.minY + titleLayout.size.height - 2.0 + (authorLayout.height.isZero ? 0.0 : (authorLayout.height - 3.0))), size: textLayout.size)\n                    \n                    if let topForumTopicRect, !isSearching {\n                        let compoundHighlightingNode: LinkHighlightingNode",
      "                    }\n                    \n                    let contentDelta = CGPoint(x: contentRect.origin.x - (strongSelf.titleNode.frame.minX - titleOffset), y: contentRect.origin.y - (strongSelf.titleNode.frame.minY - UIScreenPixel))\n                    let titleFrame = CGRect(origin: CGPoint(x: contentRect.origin.x + titleOffset, y: contentRect.origin.y + UIScreenPixel + sgCompactMessagePreviewVerticalOffset), size: titleLayout.size)\n                    strongSelf.titleNode.frame = titleFrame\n                    \n                    let authorNodeFrame = CGRect(origin: CGPoint(x: contentRect.origin.x - 1.0, y: contentRect.minY + titleLayout.size.height - 2.0 + sgCompactMessagePreviewVerticalOffset), size: authorLayout)\n                    strongSelf.authorNode.frame = authorNodeFrame\n                    let textNodeFrame = CGRect(origin: CGPoint(x: contentRect.origin.x - 1.0, y: contentRect.minY + titleLayout.size.height - 2.0 + (authorLayout.height.isZero ? 0.0 : (authorLayout.height - 3.0)) + sgCompactMessagePreviewVerticalOffset + sgCompactMessagePreviewTitleTextSpacing), size: textLayout.size)\n                    \n                    if let topForumTopicRect, !isSearching {\n                        let compoundHighlightingNode: LinkHighlightingNode"
    ],
    [
      "                    \n                    if !itemTags.isEmpty {\n                        let sizeFactor = item.presentationData.fontSize.itemListBaseFontSize / 17.0\n                        \n                        let itemTagListFrame = CGRect(origin: CGPoint(x: contentRect.minX, y: contentRect.minY + measureLayout.size.height * 2.0 + floorToScreenPixels(2.0 * sizeFactor)), size: CGSize(width: contentRect.width, height: floorToScreenPixels(20.0 * sizeFactor)))\n                        \n                        var itemTagListTransition = transition\n                        let itemTagList: ComponentView<Empty>",
      "                    \n                    if !itemTags.isEmpty {\n                        let sizeFactor = item.presentationData.fontSize.itemListBaseFontSize / 17.0\n                        // MARK: Swiftgram\n                        let sgCompactMessagePreviewTagListOffset = max(0.0, SGCompactMessagePreviewLayout.textBlockOffset(sizeFactor: sizeFactor, compactMessagePreview: sgCompactMessagePreview, compactChatList: sgCompactChatList, hasAuthorLine: false) - floorToScreenPixels(4.0 * sizeFactor))\n                        //\n                        \n                        let itemTagListFrame = CGRect(origin: CGPoint(x: contentRect.minX, y: contentRect.minY + measureLayout.size.height * 2.0 + floorToScreenPixels(2.0 * sizeFactor) + sgCompactMessagePreviewTagListOffset), size: CGSize(width: contentRect.width, height: floorToScreenPixels(20.0 * sizeFactor)))\n                        \n                        var itemTagListTransition = transition\n                        let itemTagList: ComponentView<Empty>"
    ],
    [
      "                        verifiedIconView.removeFromSuperview()\n                    }\n                    \n                    if let currentHiddenIconImage = currentHiddenIconImage {\n                        strongSelf.hiddenPeerIconNode.image = currentHiddenIconImage\n                        strongSelf.hiddenPeerIconNode.isHidden = false",
      "                        verifiedIconView.removeFromSuperview()\n                    }\n                    \n                    strongSelf.ayuOwnerBadge.image = ayuGramBadgeImage(kind: ayuBadgeKind, peerId: ayuBadgeKindPeerId)\n                    strongSelf.ayuOwnerBadge.isHidden = !ayuOwner\n                    if ayuOwner {\n                        strongSelf.mainContentContainerNode.view.addSubview(strongSelf.ayuOwnerBadge)\n                        transition.updateFrame(view: strongSelf.ayuOwnerBadge, frame: CGRect(x: nextTitleIconOrigin, y: titleFrame.maxY - lastLineRect.height * 0.5 - 9, width: 18, height: 18))\n                        nextTitleIconOrigin += 22\n                    }\n                    if let currentHiddenIconImage = currentHiddenIconImage {\n                        strongSelf.hiddenPeerIconNode.image = currentHiddenIconImage\n                        strongSelf.hiddenPeerIconNode.isHidden = false"
    ],
    [
      "                    // Separators stay out of the side safe areas. The content-aligned ones end 16pt\n                    // before the right inset; the full-width ones run to the edge unless there is a\n                    // right inset, in which case they end where the content-aligned ones do.\n                    let contentRightSeparatorInset: CGFloat = params.rightInset + 16.0\n                    let fullWidthRightSeparatorInset: CGFloat = params.rightInset.isZero ? 0.0 : contentRightSeparatorInset\n                    if case let .groupReference(groupReferenceData) = item.content, groupReferenceData.hiddenByDefault {\n                        leftSeparatorInset = params.leftInset",
      "                    // Separators stay out of the side safe areas. The content-aligned ones end 16pt\n                    // before the right inset; the full-width ones run to the edge unless there is a\n                    // right inset, in which case they end where the content-aligned ones do.\n                    let contentRightSeparatorInset: CGFloat = params.rightInset + (AyuLegacyUI.isEnabled ? 0.0 : 16.0)\n                    let fullWidthRightSeparatorInset: CGFloat = params.rightInset.isZero ? 0.0 : contentRightSeparatorInset\n                    if case let .groupReference(groupReferenceData) = item.content, groupReferenceData.hiddenByDefault {\n                        leftSeparatorInset = params.leftInset"
    ],
    [
      "                    \n                    strongSelf.updateLayout(size: CGSize(width: layout.contentSize.width, height: itemHeight), leftInset: params.leftInset, rightInset: params.rightInset)\n                    \n                    if item.editing {\n                        strongSelf.setRevealOptions((left: [], right: []), enableAnimations: item.context.sharedContext.energyUsageSettings.fullTranslucency)\n                    } else {\n                        strongSelf.setRevealOptions((left: peerLeftRevealOptions, right: peerRevealOptions), enableAnimations: item.context.sharedContext.energyUsageSettings.fullTranslucency)",
      "                    \n                    strongSelf.updateLayout(size: CGSize(width: layout.contentSize.width, height: itemHeight), leftInset: params.leftInset, rightInset: params.rightInset)\n                    \n                    if item.editing || SGSimpleSettings.shared.disableChatSwipeOptions {\n                        strongSelf.setRevealOptions((left: [], right: []), enableAnimations: item.context.sharedContext.energyUsageSettings.fullTranslucency)\n                    } else {\n                        strongSelf.setRevealOptions((left: peerLeftRevealOptions, right: peerRevealOptions), enableAnimations: item.context.sharedContext.energyUsageSettings.fullTranslucency)"
    ],
    [
      "    if canDelete {\n",
      "    if canDelete && !SGSimpleSettings.shared.disableDeleteChatSwipeOption {\n"
    ],
    [
      "            let tintedText = TextNodeTint.white(textAttributedString, enabled: item.tintsText)",
      "            let sgChatListMaxLines = sgCompactMessagePreview ? 1 : ((authorAttributedString == nil && itemTags.isEmpty && forumThread == nil && topForumTopicItems.isEmpty && !sgCompactChatList) ? 2 : 1)\n            let tintedText = TextNodeTint.white(textAttributedString, enabled: item.tintsText)"
    ],
    [
      "maximumNumberOfLines: (authorAttributedString == nil && itemTags.isEmpty && forumThread == nil && topForumTopicItems.isEmpty) ? 2 : 1,",
      "maximumNumberOfLines: sgChatListMaxLines,"
    ],
    [
      "floor(item.presentationData.fontSize.itemListBaseFontSize * 48.0 / 17.0) / avatarFrame.width",
      "floor(item.presentationData.fontSize.itemListBaseFontSize * 48.0 / 17.0) / sgAvatarScaleDivisor / avatarFrame.width"
    ],
    [
      "                    let rightAccessoryVerticalOffset: CGFloat",
      "                    let sizeFactor = item.presentationData.fontSize.itemListBaseFontSize / 17.0\n                    let sgCompactMessagePreviewBadgeOffset = SGCompactMessagePreviewLayout.badgeOffset(sizeFactor: sizeFactor, compactMessagePreview: sgCompactMessagePreview, compactChatList: sgCompactChatList)\n                    let rightAccessoryVerticalOffset: CGFloat"
    ],
    [
      "y: contentRect.maxY - badgeLayout.height + rightAccessoryVerticalOffset,",
      "y: contentRect.maxY - badgeLayout.height + rightAccessoryVerticalOffset + (sgCompactChatList ? 13.0 / sizeFactor : 0.0) - sgCompactMessagePreviewBadgeOffset,"
    ]
  ],
  "submodules/TelegramCore/Sources/State/ResetState.swift": [
    [
      "                setServerPinnedItemIds(transaction: transaction, groupId: .root, server: replacePinnedItemIds.map(PinnedItemId.peer), local: localPinnedItemIds, since: fetched.pinnedWriteMark)",
      "                if !transaction.ayuHasLocalRootPins {\n                    setServerPinnedItemIds(transaction: transaction, groupId: .root, server: replacePinnedItemIds.map(PinnedItemId.peer), local: localPinnedItemIds, since: fetched.pinnedWriteMark)\n                }"
    ],
    [
      "counterKind: .mention, topMessageId: summary.range.maxId, count: summary.count, kind: .reset",
      "counterKind: .mention, topMessageId: summary.range.maxId, count: ayuAdjustedMentionCount(transaction: transaction, peerId: peerId, count: summary.count), kind: .reset"
    ]
  ],
  "submodules/TelegramUI/Components/VideoMessageCameraScreen/Sources/VideoMessageCameraScreen.swift": [
    [
      "import Foundation\nimport UIKit\nimport Display",
      "import SGSimpleSettings\nimport Foundation\nimport UIKit\nimport Display"
    ],
    [
      "    fileprivate final class Node: ViewControllerTracingNode, ASGestureRecognizerDelegate {\n        private weak var controller: VideoMessageCameraScreen?\n        private let context: AccountContext\n        private let cameraImpl: CameraImpl\n        fileprivate var camera: CameraProtocol?\n        private var pinchStartTimestamp: Double?\n        private let updateState: ActionSlot<CameraState>",
      "    fileprivate final class Node: ViewControllerTracingNode, ASGestureRecognizerDelegate {\n        private weak var controller: VideoMessageCameraScreen?\n        private let context: AccountContext\n        private var cameraImpl: CameraImpl\n        private let usesAyuGramRoundVideoCamera: Bool\n        private var didFallbackToLegacyCamera = false\n        private let cameraFailureDisposable = MetaDisposable()\n        fileprivate var camera: CameraProtocol?\n        private var pinchStartTimestamp: Double?\n        private let updateState: ActionSlot<CameraState>"
    ],
    [
      "            self.context = controller.context\n            \n            let experimentalSettings = self.context.sharedContext.immediateExperimentalUISettings\n            let useModernVideoMessagePipeline = experimentalSettings.useModernVideoMessagePipeline ?? (self.context.getAppConfigValue(\"ios_killswitch_disable_neo_round_camera_v2\") == nil)\n            let mode: NeoCameraImpl.RoundVideoMode?\n            switch useModernVideoMessagePipeline ? experimentalSettings.videoMessageCameraMode : .legacy {\n            case .legacy:\n                mode = nil\n            case .vga:\n                mode = .vga\n            case .hdBilinear:\n                mode = .hdBilinear\n            case .hdLanczos:",
      "            self.context = controller.context\n            \n            let experimentalSettings = self.context.sharedContext.immediateExperimentalUISettings\n            let ayuVideo = AyuGramSettings.shared.video\n            AyuGramRoundVideoQuality.side = ayuVideo.roundSide\n            AyuGramRoundVideoQuality.requestedFrameRate = ayuVideo.roundFps\n            AyuGramRoundVideoQuality.prefersHEVC = ayuVideo.roundHEVC\n            AyuGramRoundVideoQuality.bitrateOverride = ayuVideo.roundBitrateOverride\n            let ayuRoundVideoOverridden = AyuGramRoundVideoQuality.isOverridden\n            let ayuRoundVideoMode: NeoCameraImpl.RoundVideoMode = AyuGramRoundVideoQuality.requestedFrameRate > AyuGramRoundVideoQuality.standardFrameRate ? .hdBilinear : .hdLanczos\n            let useModernVideoMessagePipeline = (experimentalSettings.useModernVideoMessagePipeline ?? false) || ayuRoundVideoOverridden\n            let mode: NeoCameraImpl.RoundVideoMode?\n            switch useModernVideoMessagePipeline ? experimentalSettings.videoMessageCameraMode : .legacy {\n            case .legacy:\n                mode = ayuRoundVideoOverridden ? ayuRoundVideoMode : nil\n            case .vga:\n                mode = ayuRoundVideoOverridden ? ayuRoundVideoMode : .vga\n            case .hdBilinear:\n                mode = .hdBilinear\n            case .hdLanczos:"
    ],
    [
      "            } else {\n                self.cameraImpl = LegacyCameraImpl.shared\n            }\n            self.updateState = ActionSlot<CameraState>()\n            \n            self.presentationData = controller.updatedPresentationData?.initial ?? self.context.sharedContext.currentPresentationData.with { $0 }",
      "            } else {\n                self.cameraImpl = LegacyCameraImpl.shared\n            }\n            self.usesAyuGramRoundVideoCamera = ayuRoundVideoOverridden && mode != nil\n            self.updateState = ActionSlot<CameraState>()\n            \n            self.presentationData = controller.updatedPresentationData?.initial ?? self.context.sharedContext.currentPresentationData.with { $0 }"
    ],
    [
      "            self.previewContainerView.addSubview(self.previewContainerContentView)\n                        \n            let isDualCameraEnabled = cameraImpl.isDualCameraSupported(forRoundVideo: true)\n            let isFrontPosition = \"\".isEmpty\n            \n            self.mainPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: .zero, main: true, roundVideo: true)\n            self.additionalPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: .zero, main: false, roundVideo: true)",
      "            self.previewContainerView.addSubview(self.previewContainerContentView)\n                        \n            let isDualCameraEnabled = cameraImpl.isDualCameraSupported(forRoundVideo: true)\n            // MARK: Swiftgram\n            let isFrontPosition = !SGSimpleSettings.shared.startTelescopeWithRearCam\n            \n            self.mainPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: .zero, main: true, roundVideo: true)\n            self.additionalPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: .zero, main: false, roundVideo: true)"
    ],
    [
      "        \n        deinit {\n            self.cameraStateDisposable?.dispose()\n            self.idleTimerExtensionDisposable.dispose()\n            self.backgroundView.removeFromSuperview()\n        }",
      "        \n        deinit {\n            self.cameraStateDisposable?.dispose()\n            self.cameraFailureDisposable.dispose()\n            self.idleTimerExtensionDisposable.dispose()\n            self.backgroundView.removeFromSuperview()\n        }"
    ],
    [
      "                self.requestUpdateLayout(transition: .easeInOut(duration: 0.2))\n            })\n            \n            camera.focus(at: CGPoint(x: 0.5, y: 0.5), autoFocus: true)\n            camera.startCapture()\n            ",
      "                self.requestUpdateLayout(transition: .easeInOut(duration: 0.2))\n            })\n            \n            if self.usesAyuGramRoundVideoCamera && !self.didFallbackToLegacyCamera, let reporting = camera as? RoundVideoCameraInitializationReporting {\n                self.cameraFailureDisposable.set((reporting.roundVideoInitializationFailed\n                |> filter { $0 }\n                |> take(1)\n                |> deliverOnMainQueue).startStrict(next: { [weak self] _ in\n                    Queue.mainQueue().justDispatch {\n                        guard let self else {\n                            return\n                        }\n                        let _ = self.fallbackToLegacyCamera()\n                    }\n                }))\n            }\n            \n            camera.focus(at: CGPoint(x: 0.5, y: 0.5), autoFocus: true)\n            camera.startCapture()\n            "
    ],
    [
      "            }\n        }\n        \n        @objc private func handlePinch(_ gestureRecognizer: UIPinchGestureRecognizer) {\n            switch gestureRecognizer.state {\n            case .began:",
      "            }\n        }\n        \n        fileprivate func fallbackToLegacyCamera() -> Bool {\n            guard self.usesAyuGramRoundVideoCamera, !self.didFallbackToLegacyCamera, self.results.isEmpty, let controller = self.controller, !controller.didSend else {\n                return false\n            }\n            self.didFallbackToLegacyCamera = true\n            Logger.shared.log(\"CameraNeo\", \"round video camera initialization failed, falling back to legacy camera\")\n            \n            self.cameraFailureDisposable.set(nil)\n            self.cameraStateDisposable?.dispose()\n            self.cameraStateDisposable = nil\n            self.camera?.stopCapture(invalidate: true)\n            self.camera = nil\n            \n            let cameraImpl: CameraImpl = LegacyCameraImpl.shared\n            self.cameraImpl = cameraImpl\n            let isDualCameraEnabled = cameraImpl.isDualCameraSupported(forRoundVideo: true)\n            let position = self.cameraState.position\n            \n            let previousMainPreviewView = self.mainPreviewView\n            let previousAdditionalPreviewView = self.additionalPreviewView\n            let mainPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: previousMainPreviewView.frame, main: true, roundVideo: true)\n            let additionalPreviewView = cameraImpl.makeCameraSimplePreviewView(frame: previousAdditionalPreviewView.frame, main: false, roundVideo: true)\n            if isDualCameraEnabled {\n                mainPreviewView.resetPlaceholder(front: false)\n                additionalPreviewView.resetPlaceholder(front: true)\n            } else {\n                mainPreviewView.resetPlaceholder(front: position == .front)\n            }\n            self.previewContainerContentView.insertSubview(mainPreviewView, belowSubview: self.progressView)\n            if isDualCameraEnabled {\n                self.previewContainerContentView.insertSubview(additionalPreviewView, belowSubview: self.progressView)\n            }\n            previousMainPreviewView.removeFromSuperview()\n            previousAdditionalPreviewView.removeFromSuperview()\n            self.mainPreviewView = mainPreviewView\n            self.additionalPreviewView = additionalPreviewView\n            \n            let currentState = self.cameraState\n            self.cameraState = CameraState(\n                position: position,\n                flashMode: currentState.flashMode,\n                flashModeDidChange: false,\n                flashTint: currentState.flashTint,\n                flashTintSize: currentState.flashTintSize,\n                recording: .none,\n                duration: 0.0,\n                isDualCameraEnabled: isDualCameraEnabled,\n                isViewOnceEnabled: currentState.isViewOnceEnabled\n            )\n            controller.lastActionTimestamp = nil\n            self.loadingView.alpha = 1.0\n            self.requestUpdateLayout(transition: .immediate)\n            \n            if isDualCameraEnabled {\n                mainPreviewView.removePlaceholder(delay: 0.0)\n            }\n            self.setupCamera()\n            self.withReadyCamera(isFirstTime: true, { [weak self] in\n                guard let self else {\n                    return\n                }\n                if !isDualCameraEnabled {\n                    self.mainPreviewView.removePlaceholder(delay: 0.0)\n                }\n                self.loadingView.alpha = 0.0\n                self.additionalPreviewView.removePlaceholder(delay: 0.0)\n            })\n            return true\n        }\n        \n        @objc private func handlePinch(_ gestureRecognizer: UIPinchGestureRecognizer) {\n            switch gestureRecognizer.state {\n            case .began:"
    ],
    [
      "    \n    private var validLayout: ContainerViewLayout?\n    \n    fileprivate var camera: CameraProtocol? {\n        return self.node.camera\n    }\n    ",
      "    \n    private var validLayout: ContainerViewLayout?\n    \n    public var camera: CameraProtocol? {\n        return self.node.camera\n    }\n    "
    ],
    [
      "                    outputDimensions = video.dimensions\n                } else {\n                    resource = LocalFileVideoMediaResource(randomId: Int64.random(in: Int64.min ... Int64.max), paths: videoPaths, adjustments: resourceAdjustments)\n                    let exportConfiguration = recommendedVideoExportConfiguration(values: values, duration: duration, frameRate: 30.0)\n                    outputDimensions = PixelDimensions(\n                        width: Int32(exportConfiguration.videoSettings[AVVideoWidthKey] as? Int ?? Int(video.dimensions.width)),\n                        height: Int32(exportConfiguration.videoSettings[AVVideoHeightKey] as? Int ?? Int(video.dimensions.height))",
      "                    outputDimensions = video.dimensions\n                } else {\n                    resource = LocalFileVideoMediaResource(randomId: Int64.random(in: Int64.min ... Int64.max), paths: videoPaths, adjustments: resourceAdjustments)\n                    let exportConfiguration = recommendedVideoExportConfiguration(values: values, duration: duration, frameRate: Float(AyuGramSettings.shared.video.roundFps))\n                    outputDimensions = PixelDimensions(\n                        width: Int32(exportConfiguration.videoSettings[AVVideoWidthKey] as? Int ?? Int(video.dimensions.width)),\n                        height: Int32(exportConfiguration.videoSettings[AVVideoHeightKey] as? Int ?? Int(video.dimensions.height))"
    ],
    [
      "                        self?.stopRecordingStartWatchdog()\n                        if let self, let controller = self.getController() {\n                            controller.isAwaitingFirstRecordedFrame = false\n                            controller.completion(nil, nil, nil, nil)",
      "                        if let self, let controller = self.getController(), controller.camera === camera {\n                            self.stopRecordingStartWatchdog()\n                            controller.isAwaitingFirstRecordedFrame = false\n                            if controller.node.fallbackToLegacyCamera() { return }\n                            controller.completion(nil, nil, nil, nil)"
    ],
    [
      "                        controller.updateCameraState({ $0.updatedRecording(.none) }, transition: .spring(duration: 0.4))\n                    }\n                }))",
      "                        controller.updateCameraState({ $0.updatedRecording(.none) }, transition: .spring(duration: 0.4))\n                    } else if let self, let controller = self.getController(), case .failed = result {\n                        controller.updateCameraState({ $0.updatedRecording(.none) }, transition: .spring(duration: 0.4))\n                        controller.completion(nil, nil, nil, nil)\n                    }\n                }))"
    ],
    [
      "let useModernVideoMessagePipeline = (experimentalSettings.useModernVideoMessagePipeline ?? false) || ayuRoundVideoOverridden",
      "let useModernVideoMessagePipeline = (experimentalSettings.useModernVideoMessagePipeline ?? (self.context.getAppConfigValue(\"ios_killswitch_disable_neo_round_camera_v2\") == nil)) || ayuRoundVideoOverridden"
    ]
  ],
  "submodules/TelegramUI/Sources/TelegramRootController.swift": [
    [
      "import Foundation\nimport UIKit\nimport Display",
      "import SGSimpleSettings\nimport Foundation\nimport UIKit\nimport Display"
    ],
    [
      "                        defer {\n                            EngineTempBox.shared.dispose(tempFile)\n                        }\n                        if let imageData = compressImageToJPEG(image, quality: 0.7, tempFilePath: tempFile.path) {\n                            media = .image(dimensions: dimensions, data: imageData, stickers: result.stickers)\n                        }\n                    case let .video(content, firstFrameImage, values, duration, dimensions):",
      "                        defer {\n                            EngineTempBox.shared.dispose(tempFile)\n                        }\n                        if let imageData = compressImageToJPEG(image, quality: Float(SGSimpleSettings.shared.outgoingPhotoQuality) / 100.0, tempFilePath: tempFile.path) {\n                            media = .image(dimensions: dimensions, data: imageData, stickers: result.stickers)\n                        }\n                    case let .video(content, firstFrameImage, values, duration, dimensions):"
    ],
    [
      "                            defer {\n                                EngineTempBox.shared.dispose(tempFile)\n                            }\n                            let imageData = firstFrameImage.flatMap { compressImageToJPEG($0, quality: 0.6, tempFilePath: tempFile.path) }\n                            let firstFrameFile = imageData.flatMap { data -> EngineTempBoxFile? in\n                                let file = EngineTempBox.shared.tempFile(fileName: \"image.jpg\")\n                                if let _ = try? data.write(to: URL(fileURLWithPath: file.path)) {",
      "                            defer {\n                                EngineTempBox.shared.dispose(tempFile)\n                            }\n                            let imageData = firstFrameImage.flatMap { compressImageToJPEG($0, quality: Float(SGSimpleSettings.shared.outgoingPhotoQuality) / 100.0, tempFilePath: tempFile.path) }\n                            let firstFrameFile = imageData.flatMap { data -> EngineTempBoxFile? in\n                                let file = EngineTempBox.shared.tempFile(fileName: \"image.jpg\")\n                                if let _ = try? data.write(to: URL(fileURLWithPath: file.path)) {"
    ],
    [
      "public func addRootControllers(showCallsTab: Bool, showNewsTab: Bool)",
      "public func addRootControllers(hidePhoneInSettings: Bool, showContactsTab: Bool, showCallsTab: Bool, showNewsTab: Bool)"
    ],
    [
      "public func updateRootControllers(showCallsTab: Bool, showNewsTab: Bool)",
      "public func updateRootControllers(showContactsTab: Bool, showCallsTab: Bool, showNewsTab: Bool)"
    ],
    [
      "        let contactsController = ContactsController(context: self.context)\n        contactsController.switchToChatsController",
      "        let contactsController = ContactsController(context: self.context)\n        contactsController.isTab = true\n        contactsController.switchToChatsController"
    ],
    [
      "        if !showNewsTab {\n            controllers.append(contactsController)",
      "        if showContactsTab {\n            controllers.append(contactsController)"
    ],
    [
      "        if !showNewsTab {\n            controllers.append(self.contactsController!)",
      "        if showContactsTab, let contactsController = self.contactsController {\n            controllers.append(contactsController)"
    ],
    [
      "if (self.context.sharedContext as? SharedAccountContextImpl)?.settingsV2Enabled == true {",
      "if !hidePhoneInSettings && (self.context.sharedContext as? SharedAccountContextImpl)?.settingsV2Enabled == true {"
    ],
    [
      "let peerInfoScreen = PeerInfoScreenImpl(context: self.context,",
      "let peerInfoScreen = PeerInfoScreenImpl(hidePhoneInSettings: hidePhoneInSettings, context: self.context,"
    ]
  ],
  "submodules/TranslateUI/Sources/Translate.swift": [
    [
      "    return chatTranslationAvailable\n",
      "    #if !targetEnvironment(macCatalyst)\n    return true // Preserve the fork's iOS translation availability.\n    #else\n    return chatTranslationAvailable\n    #endif\n"
    ],
    [
      "        return translationAvailability(text: text, showTranslate: showTranslate, showTranslateIfTopical: showTranslateIfTopical, translateButtonAvailable: translateButtonAvailable, dontTranslateLanguages: dontTranslateLanguages)",
      "        #if !targetEnvironment(macCatalyst)\n        translateButtonAvailable = true\n        #endif\n        return translationAvailability(text: text, showTranslate: showTranslate, showTranslateIfTopical: showTranslateIfTopical, translateButtonAvailable: translateButtonAvailable, dontTranslateLanguages: dontTranslateLanguages)"
    ]
  ]
}
REVIEWED.update({
  "submodules/ChatListUI/Sources/Node/ChatListItem.swift": [
    "5a23c8001bd",
    "fda06c0cf36"
  ],
  "submodules/TelegramCore/Sources/State/ResetState.swift": [
    "b5e84d95442",
    "bfee4c32fc9"
  ],
  "submodules/TelegramUI/Components/VideoMessageCameraScreen/Sources/VideoMessageCameraScreen.swift": [
    "8079c47e391",
    "e18edc041b7"
  ],
  "submodules/TelegramUI/Sources/TelegramRootController.swift": [
    "8356f567420",
    "66e74ffebe1"
  ],
  "submodules/TranslateUI/Sources/Translate.swift": [
    "67d0840114b",
    "604d887457b"
  ]
})
_batch_five_transform = transform


def transform(path, local, upstream):
    if path not in _BATCH_SIX:
        return _batch_five_transform(path, local, upstream)
    for old, new in _BATCH_SIX[path]:
        upstream = replace(upstream, old, new)
    return upstream


# Batch seven: retain upstream request gate, retry and counter reconciliation.
_BATCH_SEVEN = {
  "submodules/TelegramCore/Sources/Network/Network.swift": [
    [
      "import Foundation\n",
      "// MARK: Swiftgram\nimport SGSimpleSettings\n\nimport Foundation\n"
    ],
    [
      "            let context = MTContext(serialization: serialization, encryptionProvider: arguments.encryptionProvider, apiEnvironment: apiEnvironment, isTestingEnvironment: testingEnvironment, useTempAuthKeys: useTempAuthKeys)\n",
      "            let forceLocalDNS = SGSimpleSettings.shared.localDNSForProxyHost\n            let context = MTContext(serialization: serialization, encryptionProvider: arguments.encryptionProvider, apiEnvironment: apiEnvironment, isTestingEnvironment: testingEnvironment, useTempAuthKeys: useTempAuthKeys, forceLocalDNS: forceLocalDNS)\n"
    ],
    [
      "    private let isAppExtension: Bool\n",
      "    private let isAppExtension: Bool\n    let ayuOfflineGuard = AyuOfflineGuard()\n"
    ],
    [
      "        mainSessionDelegate.network = self\n",
      "        mainSessionDelegate.network = self\n        self.ayuOfflineGuard.network = self\n"
    ],
    [
      "            Logger.shared.log(\"Network\", \"contextLoggedOut\")\n",
      "            Logger.shared.log(\"Network\", \"contextLoggedOut\")\n            AyuGramSessionLog.log(\"network: logout check says the server does not know the permanent key\")\n"
    ],
    [
      "        Logger.shared.log(\"Network\", \"requestMessageServiceAuthorizationRequired\")\n",
      "        Logger.shared.log(\"Network\", \"requestMessageServiceAuthorizationRequired\")\n        AyuGramSessionLog.log(\"network: authorization required, \\(AyuGramSessionLog.lastAuthError())\")\n"
    ],
    [
      "        let requestGate = self.requestGate\n        return Signal { [requestService, requestGate] subscriber in\n            let request = NetworkEngineRequest(",
      "        let requestGate = self.requestGate\n        let ayuOfflineGuard = self.ayuOfflineGuard\n        let ayuMethodName = data.0.name\n        return Signal { [requestService, requestGate] subscriber in\n            let request = NetworkEngineRequest("
    ],
    [
      "        return Signal { [requestService, requestGate] subscriber in\n            let isLaunchLead = asLaunchLead && launchLeadAvailable.swap(false)",
      "        let ayuOfflineGuard = self.ayuOfflineGuard\n        let ayuMethodName = data.0.name\n        return Signal { [requestService, requestGate] subscriber in\n            let isLaunchLead = asLaunchLead && launchLeadAvailable.swap(false)"
    ],
    [
      "                    case let .success(response):\n                        if let result = (response.result as! BoxedMessage).body as? T {",
      "                    case let .success(response):\n                        ayuOfflineGuard.noteRequest(ayuMethodName)\n                        if let result = (response.result as! BoxedMessage).body as? T {",
      2
    ],
    [
      "        let context = MTContext(serialization: Serialization(), encryptionProvider: encryptionProvider, apiEnvironment: MTApiEnvironment(deviceModelName: nil), isTestingEnvironment: true, useTempAuthKeys: true)\n",
      "        let context = MTContext(serialization: Serialization(), encryptionProvider: encryptionProvider, apiEnvironment: MTApiEnvironment(deviceModelName: nil), isTestingEnvironment: true, useTempAuthKeys: true, forceLocalDNS: false)\n"
    ]
  ],
  "submodules/TelegramCore/Sources/State/SynchronizePeerReadState.swift": [
    [
      "import Foundation\n",
      "import SGSimpleSettings\nimport Foundation\n"
    ],
    [
      "            if let kept = readStateKeepingLocalMark(local: localReadState, server: updatedReadState) {\n",
      "            if let kept = readStateKeepingLocalMark(local: localReadState, server: updatedReadState) {\n                if AyuGramSettings.shared.snapshot.suppressRead {\n                    transaction.confirmSynchronizedIncomingReadState(peerId)\n                    return nil\n                }\n"
    ],
    [
      "private func pushPeerReadState(network: Network, postbox: Postbox, stateManager: AccountStateManager, peerId: PeerId, readState: PeerReadState) -> Signal<PeerReadState, PeerReadStateValidationError> {\n",
      "private func pushPeerReadState(network: Network, postbox: Postbox, stateManager: AccountStateManager, peerId: PeerId, readState: PeerReadState) -> Signal<PeerReadState, PeerReadStateValidationError> {\n    if AyuGramSettings.shared.snapshot.suppressRead { return .single(readState) }\n"
    ]
  ],
  "submodules/TelegramCore/Sources/State/Sync/StateReplay+Messages.swift": [
    [
      "        var resourceIds: [MediaResourceId] = []\n        transaction.deleteMessagesWithGlobalIds(ids, forEachMedia: { media in\n            addMessageMediaResourceIdsToRemove(media: media, resourceIds: &resourceIds)\n        })\n        if !resourceIds.isEmpty {\n            let _ = mediaBox.removeCachedResources(Array(Set(resourceIds)), force: true).start()\n        }\n",
      "        let restored = ayuGramRestoreNotifiedMessages(transaction: transaction, globalIds: ids)\n        let resolvedIds = Array(Set(transaction.messageIdsForGlobalIds(ids) + restored))\n        ayuGramLogDeletion(transaction: transaction, source: \"private/group\", ids: resolvedIds, unresolved: max(0, ids.count - resolvedIds.count))\n        ayuGramDeleteRemoteMessages(transaction: transaction, mediaBox: mediaBox, ids: resolvedIds)\n"
    ],
    [
      "        _internal_deleteMessages(transaction: transaction, mediaBox: mediaBox, ids: ids, manualAddMessageThreadStatsDifference: { id, add, remove in\n",
      "        ayuGramRestoreNotifiedMessages(transaction: transaction, ids: ids)\n        ayuGramLogDeletion(transaction: transaction, source: \"channel\", ids: ids)\n        ayuGramDeleteRemoteMessages(transaction: transaction, mediaBox: mediaBox, ids: ids, manualAddMessageThreadStatsDifference: { id, add, remove in\n"
    ],
    [
      "    func applyEditMessage(_ id: MessageId, _ message: StoreMessage) {\n",
      "    func applyEditMessage(_ id: MessageId, _ message: StoreMessage) {\n        let ayuEdit = ayuGramRecordEdit(transaction: transaction, mediaBox: mediaBox, id: id, updated: message)\n"
    ],
    [
      "            return .update(mergedServerMessageUpdate(previous: previousMessage, updated: message))\n",
      "            return .update(mergedServerMessageUpdate(previous: previousMessage, updated: message, ayuEdit: ayuEdit))\n"
    ]
  ]
}
REVIEWED.update({
  "submodules/TelegramCore/Sources/Network/Network.swift": [
    "99746935845dc01835afabf3f6b091a482958000",
    "1072269cd0ee38882a622b242619b814e9f570ed"
  ],
  "submodules/TelegramCore/Sources/State/SynchronizePeerReadState.swift": [
    "21107bd39b567bc9f053c4227ec7dc999650a327",
    "ab5370048d1bd13856e1696ee775ebcdc2c48fe9"
  ],
  "submodules/TelegramCore/Sources/State/Sync/StateReplay+Messages.swift": [
    "119c1fe43e8c5186a6d5d0e2a50dba0fd7c9b7af",
    "5244f7b51f129609dabde94b66ae2766878c6915"
  ]
})
_batch_six_transform = transform

def transform(path, local, upstream):
    if path not in _BATCH_SEVEN:
        return _batch_six_transform(path, local, upstream)
    for edit in _BATCH_SEVEN[path]:
        upstream = replace(upstream, edit[0], edit[1], n=edit[2] if len(edit) > 2 else 1)
    return upstream


# Batch eight: adapt the Apple speech backend to the new on-device transcription architecture.
# Retain upstream's server entitlement checks and the secret-chat on-device-only path.
_BATCH_EIGHT = {
  "submodules/TelegramUI/Components/Chat/ChatMessageInteractiveFileNode/Sources/ChatMessageInteractiveFileNode.swift": [
    [
      "import Foundation\n",
      "import SGSimpleSettings\nimport Foundation\n"
    ],
    [
      "    private func transcribe() {\n",
      "    // Keep the fork's Apple speech preference without disabling the upstream server trial or secret-chat safeguards.\n    private static func ayuUsesAppleTranscription(context: AccountContext, peerId: EnginePeer.Id) -> Bool {\n        return peerId.namespace != Namespaces.Peer.SecretChat && (context.sharedContext.immediateExperimentalUISettings.localTranscription || SGSimpleSettings.shared.transcriptionBackend == SGSimpleSettings.TranscriptionBackend.apple.rawValue)\n    }\n\n    private func transcribe() {\n"
    ],
    [
      "        if !context.isPremium, case .inProgress = self.audioTranscriptionState {",
      "        if case .inProgress = self.audioTranscriptionState {"
    ],
    [
      "if transcriptionText == nil && !LocalMessageTranscription.isEnabled(context: context, peerId: message.id.peerId) && !self.serverTranscriptionAllowed() {",
      "if transcriptionText == nil && !LocalMessageTranscription.isEnabled(context: context, peerId: message.id.peerId) && !Self.ayuUsesAppleTranscription(context: context, peerId: message.id.peerId) && !self.serverTranscriptionAllowed() {"
    ],
    [
      "                if !shouldBeginTranscription, LocalMessageTranscription.makesAnew(",
      "                if !shouldBeginTranscription, !Self.ayuUsesAppleTranscription(context: context, peerId: message.id.peerId), LocalMessageTranscription.makesAnew("
    ],
    [
      "                if LocalMessageTranscription.isEnabled(context: context, peerId: message.id.peerId) {",
      "                if LocalMessageTranscription.isEnabled(context: context, peerId: message.id.peerId) && !Self.ayuUsesAppleTranscription(context: context, peerId: message.id.peerId) {"
    ],
    [
      "                } else if context.sharedContext.immediateExperimentalUISettings.localTranscription {\n                    let appLocale = context.sharedContext.currentPresentationData.with { $0 }.strings.baseLanguageCode",
      "                } else if Self.ayuUsesAppleTranscription(context: context, peerId: message.id.peerId) {\n                    let appLocale = self.arguments?.controllerInteraction.sgGetChatPredictedLang() ?? context.sharedContext.currentPresentationData.with { $0 }.strings.baseLanguageCode"
    ],
    [
      "                    } else if LocalMessageTranscription.isEnabled(context: arguments.context, peerId: arguments.message.id.peerId) {",
      "                    } else if LocalMessageTranscription.isEnabled(context: arguments.context, peerId: arguments.message.id.peerId) || Self.ayuUsesAppleTranscription(context: arguments.context, peerId: arguments.message.id.peerId) {"
    ],
    [
      "                if LocalMessageTranscription.isLockedByTrialCooldown(context: arguments.context,",
      "                if !Self.ayuUsesAppleTranscription(context: arguments.context, peerId: arguments.message.id.peerId) && LocalMessageTranscription.isLockedByTrialCooldown(context: arguments.context,"
    ]
  ]
}
REVIEWED.update({
  "submodules/TelegramUI/Components/Chat/ChatMessageInteractiveFileNode/Sources/ChatMessageInteractiveFileNode.swift": [
    "51523233546a27a1c4abd5b29887842c94e07eb6",
    "879072447d329e0f34259a1ca15172eb67232b71"
  ]
})
_batch_seven_transform = transform

def transform(path, local, upstream):
    if path not in _BATCH_EIGHT:
        return _batch_seven_transform(path, local, upstream)
    for old, new in _BATCH_EIGHT[path]:
        upstream = replace(upstream, old, new)
    return upstream


# Batch nine: reviewed, exact-blob line edits. Positions refer to Telegram 13.5 stage 3.
# Retain both versions' independent edits, combine end-of-file declarations, and adapt
# notification metadata to storedMessage and contact search to highlightQuery.
_BATCH_NINE = {
  "Telegram/NotificationService/Sources/NotificationService.swift": [
    [
      3184,
      [],
      [
        "",
        "extension NotificationContent {",
        "    var forceIsEmpty: Bool {",
        "        if self.sgStatus.status > 1 && !self.isEmpty {",
        "            if self.isPinned {",
        "                var desiredAction = PINNED_MESSAGE_ACTION",
        "                if let chatId = chatId, let exceptionAction = PINNED_MESSAGE_ACTION_EXCEPTIONS[\"\\(chatId)\"] {",
        "                    desiredAction = exceptionAction",
        "                }",
        "                if desiredAction == \"disabled\" {",
        "                    return true",
        "                }",
        "            }",
        "            if self.isMentionOrReply {",
        "                var desiredAction = MENTION_AND_REPLY_ACTION",
        "                if let chatId = chatId, let exceptionAction = MENTION_AND_REPLY_ACTION_EXCEPTIONS[\"\\(chatId)\"] {",
        "                    desiredAction = exceptionAction",
        "                }",
        "                if desiredAction == \"disabled\" {",
        "                    return true",
        "                }",
        "            }",
        "        }",
        "        return false",
        "    }",
        "    var forceIsSilent: Bool {",
        "        if self.sgStatus.status > 1 && !self.silent {",
        "            if self.isPinned {",
        "                var desiredAction = PINNED_MESSAGE_ACTION",
        "                if let chatId = chatId, let exceptionAction = PINNED_MESSAGE_ACTION_EXCEPTIONS[\"\\(chatId)\"] {",
        "                    desiredAction = exceptionAction",
        "                }",
        "                if desiredAction == \"silenced\" {",
        "                    return true",
        "                }",
        "            }",
        "            if self.isMentionOrReply {",
        "                var desiredAction = MENTION_AND_REPLY_ACTION",
        "                if let chatId = chatId, let exceptionAction = MENTION_AND_REPLY_ACTION_EXCEPTIONS[\"\\(chatId)\"] {",
        "                    desiredAction = exceptionAction",
        "                }",
        "                if desiredAction == \"silenced\" {",
        "                    return true",
        "                }",
        "            }",
        "        }",
        "        return false",
        "    }",
        "}"
      ]
    ],
    [
      2724,
      [],
      [
        "                            if content.isEmpty || content.forceIsEmpty {",
        "                                strongSelf.removeEmptyNotifications()",
        "                            }"
      ]
    ],
    [
      2723,
      [],
      [
        "                            // MARK: Swiftgram",
        "                            strongSelf.removeEmptyNotificationsOnce()"
      ]
    ],
    [
      2693,
      [],
      [
        "    // MARK: Swiftgram",
        "    func removeEmptyNotificationsOnce() {",
        "        if !LEGACY_NOTIFICATIONS_FIX {",
        "            return",
        "        }",
        "        var emptyNotifications: [String] = []",
        "        UNUserNotificationCenter.current().getDeliveredNotifications(completionHandler: { notifications in",
        "            for notification in notifications {",
        "                if notification.request.content.threadIdentifier == \"empty-notification\" {",
        "                    emptyNotifications.append(notification.request.identifier)",
        "                }",
        "            }",
        "            if !emptyNotifications.isEmpty {",
        "                UNUserNotificationCenter.current().removeDeliveredNotifications(withIdentifiers: emptyNotifications)",
        "                #if DEBUG",
        "                NSLog(\"Empty notifications removed once. Count \\(emptyNotifications.count)\")",
        "                #endif",
        "            }",
        "        })",
        "    }",
        "    ",
        "    func removeEmptyNotifications() {",
        "        if !LEGACY_NOTIFICATIONS_FIX {",
        "            return",
        "        }",
        "        self.notificationRemovalTries += 1",
        "        if self.emptyNotificationsRemoved || self.notificationRemovalTries > self.maxNotificationRemovalTries  {",
        "            #if DEBUG",
        "            NSLog(\"Notification removal try rejected \\(self.notificationRemovalTries)\")",
        "            #endif",
        "            return",
        "        }",
        "        var emptyNotifications: [String] = []",
        "        #if DEBUG",
        "        NSLog(\"Notification removal try \\(notificationRemovalTries)\")",
        "        #endif",
        "        UNUserNotificationCenter.current().getDeliveredNotifications(completionHandler: { notifications in",
        "            for notification in notifications {",
        "                if notification.request.content.threadIdentifier == \"empty-notification\" {",
        "                    emptyNotifications.append(notification.request.identifier)",
        "                }",
        "            }",
        "            if !emptyNotifications.isEmpty {",
        "                UNUserNotificationCenter.current().removeDeliveredNotifications(withIdentifiers: emptyNotifications)",
        "                self.emptyNotificationsRemoved = true",
        "                #if DEBUG",
        "                NSLog(\"Empty notifications removed on try \\(self.notificationRemovalTries). Count \\(emptyNotifications.count)\")",
        "                #endif",
        "            } else {",
        "                self.removeEmptyNotifications()",
        "            }",
        "        })",
        "        ",
        "    }",
        "    "
      ]
    ],
    [
      2688,
      [],
      [
        "    // MARK: Swiftgram",
        "    private var emptyNotificationsRemoved: Bool = false",
        "    private var notificationRemovalTries: Int32 = 0",
        "    private let maxNotificationRemovalTries: Int32 = 30"
      ]
    ],
    [
      2654,
      [
        "                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      2635,
      [
        "                                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true)"
      ]
    ],
    [
      2594,
      [
        "                                            var content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                            var content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true)"
      ]
    ],
    [
      2542,
      [
        "                                    let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                    let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true)"
      ]
    ],
    [
      2500,
      [
        "                                            var content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                            var content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true)"
      ]
    ],
    [
      2476,
      [
        "                                _internal_deleteMessages(transaction: transaction, mediaBox: mediaBox, ids: ids, deleteMedia: true)"
      ],
      [
        "                                // MARK: AyuGram",
        "                                _internal_ayuGramDeleteNotifiedMessages(transaction: transaction, mediaBox: mediaBox, ids: ids)"
      ]
    ],
    [
      2408,
      [
        "                                                content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                                content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      2208,
      [
        "                                            let content = NotificationContent(isLockedMessage: isReaction ? isLockedMessage : isLockedStoryMessage)"
      ],
      [
        "                                            let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: isReaction ? isLockedMessage : isLockedStoryMessage, isEmpty: true)"
      ]
    ],
    [
      2127,
      [],
      [
        "                                            if let messageId, let message = storedMessage {",
        "                                                for media in message.media {",
        "                                                    if let action = media as? TelegramMediaAction, case .pinnedMessageUpdated = action.action {",
        "                                                        content.isPinned = true",
        "                                                    }",
        "                                                }",
        "                                                if messageId.peerId.namespace == Namespaces.Peer.CloudGroup || messageId.peerId.namespace == Namespaces.Peer.CloudChannel {",
        "                                                    for attribute in message.attributes {",
        "                                                        if let attribute = attribute as? NotificationInfoMessageAttribute, attribute.flags.contains(.personal) {",
        "                                                            content.isMentionOrReply = true",
        "                                                        }",
        "                                                    }",
        "                                                }",
        "                                            }"
      ]
    ],
    [
      2103,
      [
        "                                                                content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                                                content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isMentionOrReply: isMentionOrReply, chatId: chatId)"
      ]
    ],
    [
      1997,
      [
        "                                                    content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                                    content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isMentionOrReply: isMentionOrReply, chatId: chatId)"
      ]
    ],
    [
      1537,
      [
        "                                            let content = NotificationContent(isLockedMessage: isLockedMessage)"
      ],
      [
        "                                            let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: isLockedMessage)"
      ]
    ],
    [
      1535,
      [],
      [
        "                                    // MARK: Swiftgram",
        "                                    if let mediaAction = customMedia as? TelegramMediaAction, case .pinnedMessageUpdated = mediaAction.action {",
        "                                        content.isPinned = true",
        "                                    }",
        "                                    "
      ]
    ],
    [
      1505,
      [
        "                            let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                            let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true)"
      ]
    ],
    [
      1488,
      [
        "                                        var content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                        var content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1479,
      [
        "                                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1458,
      [
        "                                let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1442,
      [
        "                                        var content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                        var content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1433,
      [
        "                                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1410,
      [
        "                                let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                                let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1374,
      [
        "                            var content: NotificationContent = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                            var content: NotificationContent = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1369,
      [],
      [
        "",
        "                                    // MARK: AyuGram",
        "                                    // A message deleted before the poll stores it exists only in this",
        "                                    // notification; Save Deleted Messages keeps it from this copy.",
        "                                    if let locKey = payloadJson[\"loc-key\"] as? String, ayuGramIsMessageNotification(locKey: locKey) {",
        "                                        let text = content.body ?? \"\"",
        "                                        let attachment = ayuGramAttachmentData",
        "                                        let authorId: PeerId? = peerId.namespace == Namespaces.Peer.CloudUser ? peerId : nil",
        "                                        let threadId = (payloadJson[\"topic_id\"] as? String).flatMap { Int64($0) }",
        "                                        recordNotificationLink = recordNotificationLink",
        "                                        |> then(stateManager.postbox.transaction { transaction -> Void in",
        "                                            _internal_ayuGramRememberNotifiedMessage(transaction: transaction, id: messageIdValue, threadId: threadId, authorId: authorId, text: text, attachment: attachment)",
        "                                        }",
        "                                        |> ignoreValues)",
        "                                    }"
      ]
    ],
    [
      1296,
      [],
      [
        "                                    ayuGramAttachmentData = attachmentData"
      ]
    ],
    [
      1211,
      [
        "                            var content: NotificationContent = NotificationContent(isLockedMessage: isLockedMessage)"
      ],
      [
        "                            var content: NotificationContent = NotificationContent(sgStatus: sgStatus, isLockedMessage: isLockedMessage, isMentionOrReply: isMentionOrReply, chatId: chatId)",
        "                            content.isPinned = sgIsPinnedNotification(payload: payloadJson, aps: aps)"
      ]
    ],
    [
      1160,
      [
        "                                action = .poll(peerId: peerId, content: NotificationContent(isLockedMessage: nil), messageId: nil, reportDelivery: false, enableInlineEmoji: false)"
      ],
      [
        "                                action = .poll(peerId: peerId, content: NotificationContent(sgStatus: sgStatus, isLockedMessage: nil, isEmpty: true, isMentionOrReply: isMentionOrReply, chatId: chatId), messageId: nil, reportDelivery: false, enableInlineEmoji: false)"
      ]
    ],
    [
      1027,
      [],
      [
        "                    var ayuGramAttachmentData: Data?"
      ]
    ],
    [
      1020,
      [],
      [
        "                    let isMentionOrReply: Bool = payloadJson[\"mention\"] as? String == \"1\"",
        "                    var chatId: Int64? = nil",
        "                    if let chatIdString = payloadJson[\"chat_id\"] as? String {",
        "                        chatId = Int64(chatIdString)",
        "                    }"
      ]
    ],
    [
      1014,
      [
        "                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      1005,
      [
        "                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      996,
      [
        "                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      987,
      [
        "                        let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                        let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      956,
      [
        "                    let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                    let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      934,
      [
        "                let content = NotificationContent(isLockedMessage: nil)"
      ],
      [
        "                let content = NotificationContent(sgStatus: sgStatus, isLockedMessage: nil)"
      ]
    ],
    [
      923,
      [],
      [
        "            let sgStatus = sharedData.entries[ApplicationSpecificSharedDataKeys.sgStatus]?.get(SGStatus.self) ?? SGStatus.default"
      ]
    ],
    [
      890,
      [
        "                SharedDataKeys.loggingSettings"
      ],
      [
        "                SharedDataKeys.loggingSettings,",
        "                ApplicationSpecificSharedDataKeys.sgStatus"
      ]
    ],
    [
      757,
      [],
      [
        "// MARK: AyuGram",
        "/// Notifications that carry a message's own text or media. Self-destructing media,",
        "/// hidden previews and service events are left out.",
        "private func ayuGramIsMessageNotification(locKey: String) -> Bool {",
        "    guard locKey.hasPrefix(\"MESSAGE_\") || locKey.hasPrefix(\"CHAT_MESSAGE_\") || locKey.hasPrefix(\"CHANNEL_MESSAGE_\") else {",
        "        return false",
        "    }",
        "    if locKey.hasSuffix(\"_SECRET\") || locKey.hasSuffix(\"_NOTEXT\") {",
        "        return false",
        "    }",
        "    return ![\"MESSAGE_SCREENSHOT\", \"MESSAGE_MUTED\", \"MESSAGE_DELETED\"].contains(locKey)",
        "}",
        ""
      ]
    ],
    [
      727,
      [
        ""
      ],
      [
        "        ",
        "        // MARK: Swiftgram",
        "        if (self.isEmpty || self.forceIsEmpty) && LEGACY_NOTIFICATIONS_FIX {",
        "            content.title = \" \"",
        "            content.threadIdentifier = \"empty-notification\"",
        "            if #available(iOSApplicationExtension 15.0, iOS 15.0, *) {",
        "                content.interruptionLevel = .passive",
        "                content.relevanceScore = 0.0",
        "            }",
        "        }",
        "        ",
        "        if self.forceIsSilent {",
        "            content.sound = nil",
        "        }"
      ]
    ],
    [
      612,
      [
        "        let names = NotificationNames(title: self.title, senderName: self.sender?.name, silent: self.silent, recipientAccountName: self.recipientAccountName)"
      ],
      [
        "        let names = NotificationNames(title: self.title, senderName: self.sender?.name, silent: self.silent || self.forceIsSilent, recipientAccountName: self.recipientAccountName)"
      ]
    ],
    [
      611,
      [],
      [
        "        // MARK: Swiftgram",
        "        #if DEBUG",
        "        print(\"body:\\(content.body) silent:\\(self.silent) isMentionOrReply:\\(self.isMentionOrReply) MENTION_AND_REPLY_ACTION:\\(MENTION_AND_REPLY_ACTION) isPinned:\\(self.isPinned) PINNED_MESSAGE_ACTION:\\(PINNED_MESSAGE_ACTION)\" +  \" forceIsEmpty:\\(self.forceIsEmpty) forceIsSilent:\\(self.forceIsSilent)\")",
        "        #endif",
        "        if self.forceIsEmpty && !LEGACY_NOTIFICATIONS_FIX {",
        "            return UNNotificationContent()",
        "        }"
      ]
    ],
    [
      547,
      [],
      [
        "        string += \" isEmpty: \\(self.isEmpty),\\n\"",
        "        string += \" chatId: \\(String(describing: self.chatId)),\\n\"",
        "        string += \" isMentionOrReply: \\(self.isMentionOrReply),\\n\"",
        "        string += \" isPinned: \\(self.isPinned),\\n\"",
        "        string += \" forceIsEmpty: \\(self.forceIsEmpty),\\n\"",
        "        string += \" forceIsSilent: \\(self.forceIsSilent),\\n\"",
        "        string += \" sgStatus: \\(self.sgStatus.status),\\n\""
      ]
    ],
    [
      531,
      [],
      [
        "        self.isEmpty = isEmpty",
        "        self.isMentionOrReply = isMentionOrReply",
        "        self.chatId = chatId"
      ]
    ],
    [
      529,
      [
        "    init(isLockedMessage: String?) {"
      ],
      [
        "    init(sgStatus: SGStatus, isLockedMessage: String?, isEmpty: Bool = false, isMentionOrReply: Bool = false, chatId: Int64? = nil) {",
        "        self.sgStatus = sgStatus"
      ]
    ],
    [
      516,
      [],
      [
        "    // MARK: Swiftgram",
        "    var isEmpty: Bool",
        "    var isMentionOrReply: Bool",
        "    var isPinned: Bool = false",
        "    let chatId: Int64?",
        "    let sgStatus: SGStatus"
      ]
    ],
    [
      25,
      [],
      [
        "private let groupUserDefaults: UserDefaults? = UserDefaults(suiteName: sgAppGroupIdentifier())",
        "private let LEGACY_NOTIFICATIONS_FIX: Bool = groupUserDefaults?.bool(forKey: \"legacyNotificationsFix\") ?? false",
        "private var PINNED_MESSAGE_ACTION: String {",
        "    return groupUserDefaults?.string(forKey: \"pinnedMessageNotifications\") ?? \"default\"",
        "}",
        "private var PINNED_MESSAGE_ACTION_EXCEPTIONS: [String: String] {",
        "    return (groupUserDefaults?.dictionary(forKey: \"pinnedMessageNotificationsExceptions\") as? [String: String]) ?? [:]",
        "}",
        "private var MENTION_AND_REPLY_ACTION: String {",
        "    return groupUserDefaults?.string(forKey: \"mentionsAndRepliesNotifications\") ?? \"default\"",
        "}",
        "private var MENTION_AND_REPLY_ACTION_EXCEPTIONS: [String: String] {",
        "    return (groupUserDefaults?.dictionary(forKey: \"mentionsAndRepliesNotificationsExceptions\") as? [String: String]) ?? [:]",
        "}",
        "",
        "private func sgIsPinnedNotification(payload: [String: Any], aps: [String: Any]) -> Bool {",
        "    var locKeys: [String] = []",
        "    if let locKey = payload[\"loc-key\"] as? String {",
        "        locKeys.append(locKey)",
        "    }",
        "    if let alert = aps[\"alert\"] as? [String: Any], let locKey = alert[\"loc-key\"] as? String {",
        "        locKeys.append(locKey)",
        "    }",
        "    return locKeys.contains(where: { $0.hasPrefix(\"PINNED_\") || $0.contains(\"_PINNED_\") })",
        "}",
        ""
      ]
    ],
    [
      0,
      [],
      [
        "import SGAppGroupIdentifier"
      ]
    ]
  ],
  "submodules/ContactListUI/Sources/ContactsSearchContainerNode.swift": [
    [
      574,
      [
        "                                entries.append(.peer(index: index, theme: themeAndStrings.0, strings: themeAndStrings.1, peer: .peer(peer: peer.peer, isGlobal: true, participantCount: peer.subscribers), presence: nil, group: .global, enabled: enabled, requiresPremiumForMessaging: requiresPremiumForMessaging, displayCallIcons: displayCallIcons, highlightQuery: highlightQuery))"
      ],
      [
        "                                let group: ContactListSearchGroup = ayuGramFakeNumberHolderText(peer: peer.peer, query: query, locale: themeAndStrings.1.baseLanguageCode).map { .ayuFake($0) } ?? .global",
        "                                entries.append(.peer(index: index, theme: themeAndStrings.0, strings: themeAndStrings.1, peer: .peer(peer: peer.peer, isGlobal: true, participantCount: peer.subscribers), presence: nil, group: group, enabled: enabled, requiresPremiumForMessaging: requiresPremiumForMessaging, displayCallIcons: displayCallIcons, highlightQuery: highlightQuery))"
      ]
    ],
    [
      367,
      [
        "                        |> map { ($0.0, $0.1) }"
      ],
      [
        "                        |> mapToSignal { result -> Signal<([FoundPeer], [FoundPeer])?, NoError> in",
        "                            return ayuGramFakeNumberHolderPeer(engine: context.engine, query: query)",
        "                            |> map { fakeHolder -> ([FoundPeer], [FoundPeer])? in",
        "                                guard let fakeHolder, !result.0.contains(where: { $0.peer.id == fakeHolder.id }), !result.1.contains(where: { $0.peer.id == fakeHolder.id }) else {",
        "                                    return (result.0, result.1)",
        "                                }",
        "                                return (result.0, result.1 + [FoundPeer(peer: fakeHolder, subscribers: nil)])",
        "                            }",
        "                        }"
      ]
    ],
    [
      162,
      [],
      [
        "                    case let .ayuFake(text):",
        "                        header = ChatListSearchItemHeader(type: .globalPeers, theme: theme, strings: strings, actionTitle: nil, action: nil)",
        "                        status = .custom(string: NSAttributedString(string: text, font: Font.regular(13.0), textColor: theme.list.itemDestructiveColor), multiline: false, isActive: false, icon: nil)"
      ]
    ],
    [
      25,
      [],
      [
        "    case ayuFake(String)"
      ]
    ],
    [
      21,
      [
        "private enum ContactListSearchGroup {"
      ],
      [
        "private enum ContactListSearchGroup: Equatable {"
      ]
    ],
    [
      20,
      [],
      [
        "import AyuGramProfileExtras"
      ]
    ]
  ],
  "submodules/Postbox/Sources/Postbox.swift": [
    [
      6297,
      [],
      [
        "",
        "",
        "// MARK: Swiftgram",
        "extension PostboxImpl {",
        "    func searchLocalPeerId(query: String) -> PeerId? {",
        "        var result: PeerId? = nil",
        "        let minus100Prefix = \"-100\"",
        "        var query = query",
        "        if query.hasPrefix(minus100Prefix) {",
        "            query = String(query.dropFirst(minus100Prefix.count))",
        "        }",
        "        guard let queryInt64 = Int64(query) else { return nil }",
        "        let possiblePeerId = PeerId(queryInt64)",
        "        ",
        "        ",
        "        if self.cachedPeerDataTable.get(possiblePeerId) != nil {",
        "            #if DEBUG",
        "            print(\"Found peer \\(queryInt64) in cachedPeerDataTable\")",
        "            #endif",
        "            return possiblePeerId",
        "        }",
        "        ",
        "        if self.peerTable.get(possiblePeerId) != nil {",
        "            #if DEBUG",
        "            print(\"Found peer \\(queryInt64) in peerTable\")",
        "            #endif",
        "            return possiblePeerId",
        "        }",
        "        ",
        "        self.valueBox.scanInt64(self.chatListIndexTable.table, keys: { key in",
        "            let peerId = PeerId(key)",
        "            let peerIdInt64 = peerId.id._internalGetInt64Value()",
        "            if queryInt64 == peerIdInt64 /* /* For basic groups */ || abs(queryInt64) == peerIdInt64 */ {",
        "                #if DEBUG",
        "                print(\"Found peer \\(queryInt64) in chatListIndexTable\")",
        "                #endif",
        "                result = peerId",
        "                return false",
        "            }",
        "            return true",
        "        })",
        "        ",
        "        return result",
        "    }",
        "}"
      ]
    ],
    [
      4781,
      [],
      [
        "        // MARK: Swiftgram",
        "        if let peerId = self.searchLocalPeerId(query: query) {",
        "            chatPeerIds.append(peerId)",
        "        }",
        "        //"
      ]
    ],
    [
      3461,
      [],
      [
        "        if let ids = self.getPreferencesEntry(key: Transaction.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids {",
        "            // Prune deleted/archived chats and restore local ranks after server updates.",
        "            let activeIds = ids.filter { self.getPeerChatListInclusion(PeerId($0)).groupId == .root }",
        "            if activeIds != ids {",
        "                self.setPreferencesEntry(key: Transaction.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: activeIds)))",
        "            }",
        "            self.setPinnedItemIds(groupId: .root, itemIds: activeIds.map { .peer(PeerId($0)) })",
        "        }"
      ]
    ],
    [
      3184,
      [
        "                        resultIds.append(contentsOf:  self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: item.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations))"
      ],
      [
        "                        resultIds.append(contentsOf:  self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: item.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize))"
      ]
    ],
    [
      3179,
      [
        "        var resultIds = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: messageIndex, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)"
      ],
      [
        "        var resultIds = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: messageIndex, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize)"
      ]
    ],
    [
      3172,
      [
        "                    let _ = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: topMessage.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)"
      ],
      [
        "                    let _ = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: topMessage.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize)"
      ]
    ],
    [
      3166,
      [
        "    fileprivate func applyInteractiveReadMaxIndex(messageIndex: MessageIndex) -> [MessageId] {"
      ],
      [
        "    fileprivate func applyInteractiveReadMaxIndex(messageIndex: MessageIndex, synchronize: Bool) -> [MessageId] {"
      ]
    ],
    [
      3099,
      [
        "    fileprivate func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace?, _ f: (Message) -> Bool) {",
        "        for index in self.messageHistoryTable.allMessageIndices(peerId: peerId, namespace: namespace) {"
      ],
      [
        "    fileprivate func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace?, reversed: Bool = false, _ f: (Message) -> Bool) {",
        "        var indexes = self.messageHistoryTable.allMessageIndices(peerId: peerId, namespace: namespace)",
        "        if reversed { indexes.reverse() }",
        "        for index in indexes {"
      ]
    ],
    [
      1110,
      [
        "    public func setPinnedItemIds(groupId: PeerGroupId, itemIds: [PinnedItemId]) {"
      ],
      [
        "    public func setPinnedItemIds(groupId: PeerGroupId, itemIds: [PinnedItemId], fromServer: Bool = false) {",
        "        if groupId == .root, ayuHasLocalRootPins {",
        "            if fromServer { return }",
        "            let ids = itemIds.map { item -> Int64 in",
        "                switch item { case let .peer(peerId): return peerId.toInt64() }",
        "            }",
        "            setPreferencesEntry(key: Self.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: ids)))",
        "        }"
      ]
    ],
    [
      1102,
      [],
      [
        "        if groupId == .root, let ids = getPreferencesEntry(key: Self.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids {",
        "            return ids.map { .peer(PeerId($0)) }",
        "        }"
      ]
    ],
    [
      1101,
      [],
      [
        "    public static let ayuLocalRootPinsKey = ValueBoxKey(\"ayu.local-root-pins.v1\")",
        "    public var ayuHasLocalRootPins: Bool {",
        "        getPreferencesEntry(key: Self.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids != nil",
        "    }",
        "    public func ayuEnableLocalRootPins() {",
        "        if !ayuHasLocalRootPins {",
        "            let ids = getPinnedItemIds(groupId: .root).map { item -> Int64 in",
        "                switch item { case let .peer(peerId): return peerId.toInt64() }",
        "            }",
        "            setPreferencesEntry(key: Self.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: ids)))",
        "        }",
        "    }"
      ]
    ],
    [
      427,
      [
        "            return postbox.applyInteractiveReadMaxIndex(messageIndex: messageIndex)"
      ],
      [
        "            return postbox.applyInteractiveReadMaxIndex(messageIndex: messageIndex, synchronize: synchronize)"
      ]
    ],
    [
      424,
      [
        "    public func applyInteractiveReadMaxIndex(_ messageIndex: MessageIndex) -> [MessageId] {"
      ],
      [
        "    public func applyInteractiveReadMaxIndex(_ messageIndex: MessageIndex, synchronize: Bool = true) -> [MessageId] {"
      ]
    ],
    [
      223,
      [
        "    public func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace? = nil, _ f: (Message) -> Bool) {",
        "        self.postbox?.withAllMessages(peerId: peerId, namespace: namespace, f)"
      ],
      [
        "    public func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace? = nil, reversed: Bool = false, _ f: (Message) -> Bool) {",
        "        self.postbox?.withAllMessages(peerId: peerId, namespace: namespace, reversed: reversed, f)"
      ]
    ]
  ],
  "submodules/TelegramCore/Sources/TelegramEngine/Messages/TelegramEngineMessages.swift": [
    [
      2480,
      [],
      [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "// MARK: Swiftgram",
        "private func sgWrappedTranslateSingle(",
        "    text: String,",
        "    toLang: String,",
        "    `default`: Signal<(String, [MessageTextEntity])?, TranslationError>",
        ") -> Signal<(String, [MessageTextEntity])?, TranslationError> {",
        "    if SGSimpleSettings.shared.translationBackend == SGSimpleSettings.TranslationBackend.gtranslate.rawValue {",
        "        return gtranslate(text, toLang)",
        "            |> map { ($0, []) }",
        "            |> mapError { _ in .generic }",
        "    }",
        "",
        "    return `default`",
        "        |> `catch` { originalError in",
        "            gtranslate(text, toLang)",
        "                |> map { ($0, []) }",
        "                |> mapError { _ in originalError }",
        "        }",
        "}",
        "",
        "private func sgWrappedTranslateMultiple(",
        "    texts: [(String, [MessageTextEntity])],",
        "    toLang: String,",
        "    `default`: Signal<[(String, [MessageTextEntity])], TranslationError>",
        ") -> Signal<[(String, [MessageTextEntity])], TranslationError> {",
        "    if SGSimpleSettings.shared.translationBackend == SGSimpleSettings.TranslationBackend.gtranslate.rawValue {",
        "        let translatedSignals: [Signal<(String, [MessageTextEntity]), TranslationError>] = texts.map { (text, _) in",
        "            gtranslate(text, toLang)",
        "                |> map { ($0, []) }",
        "                |> mapError { _ in .generic }",
        "        }",
        "        return combineLatest(translatedSignals)",
        "    }",
        "",
        "    return `default`",
        "        |> `catch` { originalError in",
        "            let translatedSignals: [Signal<(String, [MessageTextEntity]), TranslationError>] = texts.map { (text, _) in",
        "                gtranslate(text, toLang)",
        "                    |> map { ($0, []) }",
        "                    |> mapError { _ in originalError }",
        "            }",
        "            return combineLatest(translatedSignals)",
        "        }",
        "}"
      ]
    ],
    [
      2296,
      [
        "            return _internal_composeAIMessage(account: self.account, text: text, mode: mode)"
      ],
      [
        "            let base = _internal_composeAIMessage(account: self.account, text: text, mode: mode)",
        "            guard case let .translate(toLanguage, _, _) = mode, case let .plain(plainText, _) = text, !plainText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {",
        "                return base",
        "            }",
        "            let google: Signal<TelegramAIComposeMessageResult, TelegramAIComposeMessageError> = gtranslate(plainText, toLanguage)",
        "            |> map { translated -> TelegramAIComposeMessageResult in",
        "                return TelegramAIComposeMessageResult(text: .plain(text: translated, entities: []), diffRanges: [])",
        "            }",
        "            |> mapError { _ -> TelegramAIComposeMessageError in",
        "                return .generic",
        "            }",
        "            if SGSimpleSettings.shared.translationBackend == SGSimpleSettings.TranslationBackend.gtranslate.rawValue {",
        "                return google",
        "            }",
        "            return base",
        "            |> `catch` { error -> Signal<TelegramAIComposeMessageResult, TelegramAIComposeMessageError> in",
        "                return google",
        "                |> mapError { _ -> TelegramAIComposeMessageError in",
        "                    return error",
        "                }",
        "            }"
      ]
    ],
    [
      2035,
      [],
      [
        "            // MARK: Swiftgram",
        "            if SGSimpleSettings.shared.isStealthModeEnabled {",
        "                return .never()",
        "            }"
      ]
    ],
    [
      990,
      [],
      [
        "",
        "        // MARK: Swiftgram",
        "        public func translateMessagesViaText(messagesDict: [EngineMessage.Id: String], fromLang: String?, toLang: String, generateEntitiesFunction: @escaping (String) -> [MessageTextEntity], enableLocalIfPossible: Bool) -> Signal<Never, TranslationError> {",
        "            return _internal_translateMessagesViaText(account: self.account, messagesDict: messagesDict, fromLang: fromLang, toLang: toLang, enableLocalIfPossible: enableLocalIfPossible, generateEntitiesFunction: generateEntitiesFunction)",
        "        }"
      ]
    ],
    [
      965,
      [
        "            return _internal_translateTexts(network: self.account.network, texts: texts, toLang: toLang, tone: tone)"
      ],
      [
        "            return sgWrappedTranslateMultiple(texts: texts,toLang: toLang, default: _internal_translateTexts(network: self.account.network, texts: texts, toLang: toLang, tone: tone))"
      ]
    ],
    [
      922,
      [
        "                return _internal_translate(network: self.account.network, text: text, toLang: toLang, entities: entities, tone: tone)"
      ],
      [
        "                return sgWrappedTranslateSingle(text: text, toLang: toLang, default: _internal_translate(network: self.account.network, text: text, toLang: toLang, entities: entities, tone: tone))"
      ]
    ],
    [
      919,
      [
        "                    return _internal_translate(network: self.account.network, text: text, toLang: toLang, entities: entities, tone: tone, peer: inputPeer, messageId: messageId.id)"
      ],
      [
        "                    return sgWrappedTranslateSingle(text: text, toLang: toLang, default: _internal_translate(network: self.account.network, text: text, toLang: toLang, entities: entities, tone: tone, peer: inputPeer, messageId: messageId.id))"
      ]
    ],
    [
      679,
      [
        "        public func requestChatContextResults(botId: PeerId, peerId: PeerId, query: String, location: Signal<(Double, Double)?, NoError> = .single(nil), offset: String, incompleteResults: Bool = false, staleCachedResults: Bool = false) -> Signal<RequestChatContextResultsResult?, RequestChatContextResultsError> {",
        "            return _internal_requestChatContextResults(account: self.account, botId: botId, peerId: peerId, query: query, location: location, offset: offset, incompleteResults: incompleteResults, staleCachedResults: staleCachedResults)"
      ],
      [
        "        public func requestChatContextResults(IQTP: Bool = false, botId: PeerId, peerId: PeerId, query: String, location: Signal<(Double, Double)?, NoError> = .single(nil), offset: String, incompleteResults: Bool = false, staleCachedResults: Bool = false) -> Signal<RequestChatContextResultsResult?, RequestChatContextResultsError> {",
        "            return _internal_requestChatContextResults(IQTP: IQTP, account: self.account, botId: botId, peerId: peerId, query: query, location: location, offset: offset, incompleteResults: incompleteResults, staleCachedResults: staleCachedResults)"
      ]
    ],
    [
      289,
      [],
      [
        "            // TODO(swiftgram): Try to fallback on error when searching. RX is hard...",
        "            |> mapToSignal { result -> Signal<(SearchMessagesResult, SearchMessagesState), NoError> in",
        "                if (result.0.totalCount > 0) {",
        "                    return .single(result)",
        "                }",
        "                return _internal_searchMessages(account: self.account, location: location, query: query, state: state, centerId: centerId, limit: limit, forceLocal: true)",
        "            }"
      ]
    ],
    [
      242,
      [],
      [
        "        /// Explicit user action: Telegram readHistory is cumulative up to this ID.",
        "        public func ayuReportRead(messageId: MessageId, threadId: Int64? = nil) -> Signal<Bool, NoError> {",
        "            return _internal_ayuReportRead(account: self.account, messageId: messageId, threadId: threadId)",
        "        }",
        "",
        "        /// Explicit content-view receipt; intentionally starts the native expiry.",
        "        public func ayuReportContentViewed(messageId: MessageId) -> Signal<Bool, NoError> {",
        "            return _internal_ayuReportContentViewed(account: self.account, messageId: messageId)",
        "        }",
        "",
        "        /// AyuGram chat export: one page of the peer's server history, newest first, older than",
        "        /// `offsetId` (0 = newest). Nil on failure, empty at the start of the chat.",
        "        public func ayuExportHistoryPage(peerId: EnginePeer.Id, offsetId: Int32, limit: Int32 = 100) -> Signal<(messages: [EngineMessage], totalCount: Int)?, NoError> {",
        "            return _internal_ayuExportHistoryPage(account: self.account, peerId: peerId, offsetId: offsetId, limit: limit)",
        "            |> map { result -> (messages: [EngineMessage], totalCount: Int)? in",
        "                guard let result = result else {",
        "                    return nil",
        "                }",
        "                return (messages: result.messages.map(EngineMessage.init), totalCount: result.totalCount)",
        "            }",
        "        }",
        ""
      ]
    ],
    [
      0,
      [],
      [
        "import SGGTranslate",
        "import SGSimpleSettings"
      ]
    ]
  ],
  "submodules/TelegramUI/Sources/Chat/ChatControllerLoadDisplayNode.swift": [
    [
      1987,
      [
        "                strongSelf.forwardMessages(messageIds: forwardMessageIds)"
      ],
      [
        "                // MARK: Swiftgram",
        "                if let mode = mode {",
        "                    switch (mode) {",
        "                        case \"forwardMessagesToCloudWithNoNamesAndOpen\":",
        "                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: true, openCloud: true)",
        "                        case \"forwardMessagesToCloud\":",
        "                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: false, openCloud: false)",
        "                        case \"forwardMessagesWithNoNames\":",
        "                            strongSelf.forwardMessages(forceHideNames: true, messageIds: forwardMessageIds, options: ChatInterfaceForwardOptionsState(hideNames: true, hideCaptions: false, unhideNamesOnCaptionChange: false))",
        "                        default:",
        "                            strongSelf.forwardMessages(messageIds: forwardMessageIds)",
        "                    }",
        "                } else {",
        "                    strongSelf.forwardMessages(messageIds: forwardMessageIds)",
        "                }",
        ""
      ]
    ],
    [
      1979,
      [
        "        }, forwardMessages: { [weak self] messages in"
      ],
      [
        "        }, forwardMessages: { [weak self] messages, mode in"
      ]
    ],
    [
      1969,
      [
        "                    strongSelf.forwardMessages(messageIds: forwardMessageIds)"
      ],
      [
        "                    // MARK: Swiftgram",
        "                    if let mode = mode {",
        "                        switch (mode) {",
        "                        case \"toCloud\":",
        "                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: false, openCloud: false, resetCurrent: true)",
        "                        case \"hideNames\":",
        "                            strongSelf.forwardMessages(forceHideNames: true, messageIds: forwardMessageIds, options: ChatInterfaceForwardOptionsState(hideNames: true, hideCaptions: false, unhideNamesOnCaptionChange: false))",
        "                        default:",
        "                            strongSelf.forwardMessages(messageIds: forwardMessageIds)",
        "                        }",
        "                    } else {",
        "                        strongSelf.forwardMessages(messageIds: forwardMessageIds)",
        "                    }"
      ]
    ],
    [
      1964,
      [
        "        }, forwardSelectedMessages: { [weak self] in"
      ],
      [
        "        }, forwardSelectedMessages: { [weak self] mode in"
      ]
    ],
    [
      1489,
      [],
      [
        "                                        ",
        "                                        if AyuGramSettings.shared.snapshot.suppressRead {",
        "                                            let context = strongSelf.context",
        "                                            let threadId = strongSelf.chatLocation.threadId",
        "                                            Queue.mainQueue().after(0.5) {",
        "                                                context.account.viewTracker.updateMarkReactionsAndVotesSeenForMessageIds(messageIds: Set([messageId]))",
        "                                            }",
        "                                            Queue.mainQueue().after(2.5) {",
        "                                                let _ = context.engine.messages.earliestUnseenPersonalReactionMessage(peerId: peerId, threadId: threadId).startStandalone()",
        "                                            }",
        "                                        }"
      ]
    ],
    [
      1422,
      [
        "                                    strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)))"
      ],
      [
        "                                    if AyuGramSettings.shared.snapshot.suppressRead {",
        "                                        let context = strongSelf.context",
        "                                        let threadId = strongSelf.chatLocation.threadId",
        "                                        strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)), completion: {",
        "                                            context.account.viewTracker.updateMarkMentionsSeenForMessageIds(messageIds: Set([messageId]))",
        "                                            Queue.mainQueue().after(2.0) {",
        "                                                let _ = context.engine.messages.earliestUnseenPersonalMentionMessage(peerId: peerId, threadId: threadId).startStandalone()",
        "                                            }",
        "                                        })",
        "                                    } else {",
        "                                        strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)))",
        "                                    }"
      ]
    ],
    [
      910,
      [],
      [
        "            self.ayuSendActionToken += 1",
        "            var ayuGhostSchedule = AyuGramSettings.shared.extra.scheduleInGhost && AyuGramSettings.shared.snapshot.ghostMode",
        "            if case .scheduledMessages = self.presentationInterfaceState.subject {",
        "                ayuGhostSchedule = false",
        "            }",
        "            if ayuGhostSchedule {",
        "                let token = self.ayuSendActionToken",
        "                Queue.mainQueue().after(0.3, { [weak self] in",
        "                    guard let self, self.ayuSendActionToken == token, self.layoutActionOnViewTransitionAction != nil else {",
        "                        return",
        "                    }",
        "                    self.layoutActionOnViewTransitionAction = nil",
        "                    self.chatDisplayNode.historyNode.layoutActionOnViewTransition = nil",
        "                    f()",
        "                })",
        "            }"
      ]
    ],
    [
      0,
      [],
      [
        "import SGSimpleSettings"
      ]
    ]
  ]
}
REVIEWED.update({
  "Telegram/NotificationService/Sources/NotificationService.swift": [
    "81e8c20bd27eaf961b6d0f57e579ee5b2a9f301c",
    "ed33f19b3056f3ba2fef93c9e5c7df74520a50d2"
  ],
  "submodules/ContactListUI/Sources/ContactsSearchContainerNode.swift": [
    "616022e7990a87f205ef0bc013cb47ed11e250a6",
    "f35d0e3ba0ff2fdcff8eaa6dc2785d5e8aa936c4"
  ],
  "submodules/Postbox/Sources/Postbox.swift": [
    "b8ecb25ea387080fb111643be4fc3741736f0886",
    "f16f009289878dce2e2262035e70349a32e2fa4b"
  ],
  "submodules/TelegramCore/Sources/TelegramEngine/Messages/TelegramEngineMessages.swift": [
    "4a1d83f37b32c762ce541a291f7a72b487235c55",
    "7feca91713dd0f921c592c1fe53338911f510605"
  ],
  "submodules/TelegramUI/Sources/Chat/ChatControllerLoadDisplayNode.swift": [
    "fa02c8936542eaa07ed5d96b45edd5e763afa2db",
    "bacb57f896e28794fef4e58b8f6855cb38784717"
  ]
})
_batch_eight_transform = transform

def transform(path, local, upstream):
    if path not in _BATCH_NINE:
        return _batch_eight_transform(path, local, upstream)
    lines = upstream.split('\n')
    for at, old, new in _BATCH_NINE[path]:
        if lines[at:at+len(old)] != old:
            raise ValueError(f'Line anchor changed: {path}:{at+1}')
        lines[at:at+len(old)] = new
    return '\n'.join(lines)


# Batch nine: reviewed folder gestures and contact search; retain upstream tab swipes and title highlighting.
import json as _batch_nine_json
_BATCH_NINE = _batch_nine_json.loads("{\"submodules/ChatListUI/Sources/ChatListControllerNode.swift\":[[\"import Foundation\\nimport UIKit\\nimport AsyncDisplayKit\\n\",\"import SGSimpleSettings\\nimport Foundation\\nimport UIKit\\nimport AsyncDisplayKit\\n\",1],[\"guard self.availableFilters.count > 1 || (self.controller?.isStoryPostingAvailable == true && !(self.context.sharedContext.callManager?.hasActiveCall ?? false)) else {\",\"guard self.availableFilters.count > 1 || (self.controller?.isStoryPostingAvailable == true && !(self.context.sharedContext.callManager?.hasActiveCall ?? false) && !SGSimpleSettings.shared.disableSwipeToRecordStory) else {\",1],[\"            } else {\\n                return [.rightEdge]\\n            }\\n        }, edgeWidth: .widthMultiplier(factor: 1.0 / 6.0, min: 22.0, max: 80.0))\\n        panRecognizer.delegate = self.wrappedGestureRecognizerDelegate\\n        panRecognizer.delaysTouchesBegan = false\\n        panRecognizer.cancelsTouchesInView = true\\n\",\"            } else {\\n                return [.rightEdge]\\n            }\\n        }, edgeWidth: SGSimpleSettings.shared.disableChatSwipeOptions ? .widthMultiplier(factor: 1.0 / 6.0, min: 0.0, max: 0.0) : .widthMultiplier(factor: 1.0 / 6.0, min: 22.0, max: 80.0))\\n        panRecognizer.delegate = self.wrappedGestureRecognizerDelegate\\n        panRecognizer.delaysTouchesBegan = false\\n        panRecognizer.cancelsTouchesInView = true\\n\",1],[\"    }\\n    \\n    @objc private func panGesture(_ recognizer: InteractiveTransitionGestureRecognizer) {\\n        let filtersLimit = self.filtersLimit.flatMap({ $0 + 1 }) ?? Int32(self.availableFilters.count)\\n        let maxFilterIndex = min(Int(filtersLimit), self.availableFilters.count) - 1\\n\\n        let canOpenStoryCamera = self.validLayout?.0.metrics.widthClass == .compact\\n            && self.availableFilters.first?.id == self.selectedId\\n            && !recognizer.currentAllowedDirections.intersection(.right).isEmpty\\n            && self.controller?.isStoryPostingAvailable == true\\n            && !(self.context.sharedContext.callManager?.hasActiveCall ?? false)\\n        let hasLiveStream = canOpenStoryCamera && self.controller?.chatListHeaderView()?.storyPeerListView()?.isLiveStreaming == true\\n        \\n        switch recognizer.state {\\n\",\"    }\\n    \\n    @objc private func panGesture(_ recognizer: InteractiveTransitionGestureRecognizer) {\\n        // MARK: Swiftgram\\n        var _availableFilters = self.availableFilters\\n        if SGSimpleSettings.shared.allChatsHidden {\\n            _availableFilters.removeAll { $0 == .all }\\n        }\\n        let filtersLimit = self.filtersLimit.flatMap({ $0 + 1 }) ?? Int32(_availableFilters.count)\\n        let maxFilterIndex = min(Int(filtersLimit), _availableFilters.count) - 1\\n\\n        let canOpenStoryCamera = self.validLayout?.0.metrics.widthClass == .compact\\n            && _availableFilters.first?.id == self.selectedId\\n            && !recognizer.currentAllowedDirections.intersection(.right).isEmpty\\n            && self.controller?.isStoryPostingAvailable == true\\n            && !(self.context.sharedContext.callManager?.hasActiveCall ?? false)\\n            && !SGSimpleSettings.shared.disableSwipeToRecordStory\\n        let hasLiveStream = canOpenStoryCamera && self.controller?.chatListHeaderView()?.storyPeerListView()?.isLiveStreaming == true\\n        \\n        switch recognizer.state {\\n\",1],[\"                }\\n            }\\n        case .changed:\\n            if let (layout, navigationBarHeight, visualNavigationHeight, originalNavigationHeight: originalNavigationHeight, cleanNavigationBarHeight, insets, isReorderingFilters, isEditing, inlineNavigationLocation, inlineNavigationTransitionFraction, storiesInset) = self.validLayout, let selectedIndex = self.availableFilters.firstIndex(where: { $0.id == self.selectedId }) {\\n                let translation = recognizer.translation(in: self.view)\\n                var transitionFraction = translation.x / layout.size.width\\n                \\n\",\"                }\\n            }\\n        case .changed:\\n            if let (layout, navigationBarHeight, visualNavigationHeight, originalNavigationHeight: originalNavigationHeight, cleanNavigationBarHeight, insets, isReorderingFilters, isEditing, inlineNavigationLocation, inlineNavigationTransitionFraction, storiesInset) = self.validLayout, let selectedIndex = _availableFilters.firstIndex(where: { $0.id == self.selectedId }) {\\n                let translation = recognizer.translation(in: self.view)\\n                var transitionFraction = translation.x / layout.size.width\\n                \\n\",1],[\"                self.pinnedHeaderDisplayFractionUpdated?(transition)\\n            }\\n        case .cancelled, .ended:\\n            if let (layout, navigationBarHeight, visualNavigationHeight, originalNavigationHeight: originalNavigationHeight, cleanNavigationBarHeight, insets, isReorderingFilters, isEditing, inlineNavigationLocation, inlineNavigationTransitionFraction, storiesInset) = self.validLayout, let selectedIndex = self.availableFilters.firstIndex(where: { $0.id == self.selectedId }) {\\n                let translation = recognizer.translation(in: self.view)\\n                let velocity = recognizer.velocity(in: self.view)\\n                var directionIsToRight: Bool?\\n\",\"                self.pinnedHeaderDisplayFractionUpdated?(transition)\\n            }\\n        case .cancelled, .ended:\\n            if let (layout, navigationBarHeight, visualNavigationHeight, originalNavigationHeight: originalNavigationHeight, cleanNavigationBarHeight, insets, isReorderingFilters, isEditing, inlineNavigationLocation, inlineNavigationTransitionFraction, storiesInset) = self.validLayout, let selectedIndex = _availableFilters.firstIndex(where: { $0.id == self.selectedId }) {\\n                let translation = recognizer.translation(in: self.view)\\n                let velocity = recognizer.velocity(in: self.view)\\n                var directionIsToRight: Bool?\\n\",1],[\"                    } else {\\n                        updatedIndex = max(updatedIndex - 1, 0)\\n                    }\\n                    let switchToId = self.availableFilters[updatedIndex].id\\n                    if switchToId != self.selectedId, let itemNode = self.itemNodes[switchToId] {\\n                        // It may have loaded or reloaded after the last change of the swipe.\\n                        self.scrollToNavigationBarOffset(itemNode: itemNode)\\n\",\"                    } else {\\n                        updatedIndex = max(updatedIndex - 1, 0)\\n                    }\\n                    let switchToId = _availableFilters[updatedIndex].id\\n                    if switchToId != self.selectedId, let itemNode = self.itemNodes[switchToId] {\\n                        // It may have loaded or reloaded after the last change of the swipe.\\n                        self.scrollToNavigationBarOffset(itemNode: itemNode)\\n\",1],[\"    private var tapRecognizer: UITapGestureRecognizer?\\n    var navigationBar: NavigationBar?\\n    let navigationBarView = ComponentView<Empty>()\\n    weak var controller: ChatListControllerImpl?\\n    \\n    private var toolbar: ComponentView<Empty>?\\n    var toolbarData: Toolbar?\\n    var toolbarActionSelected: ((ToolbarActionOption) -> Void)?\\n    \\n\",\"    private var tapRecognizer: UITapGestureRecognizer?\\n    var navigationBar: NavigationBar?\\n    let navigationBarView = ComponentView<Empty>()\\n    let sgFoldersView = ComponentView<Empty>()\\n    weak var controller: ChatListControllerImpl?\\n    \\n    private var toolbar: ComponentView<Empty>?\\n    private var legacyToolbarNode: ToolbarNode?\\n    var toolbarData: Toolbar?\\n    var toolbarActionSelected: ((ToolbarActionOption) -> Void)?\\n    \\n\",1],[\"        \\n        self.addSubnode(self.mainContainerNode)\\n        \\n        self.mainContainerNode.contentOffsetChanged = { [weak self] offset, listView in\\n            self?.contentOffsetChanged(offset: offset, listView: listView, isPrimary: true)\\n        }\\n\",\"        \\n        self.addSubnode(self.mainContainerNode)\\n        \\n        \\n        self.mainContainerNode.contentOffsetChanged = { [weak self] offset, listView in\\n            self?.contentOffsetChanged(offset: offset, listView: listView, isPrimary: true)\\n        }\\n\",1],[\"        \\n        self.backgroundColor = self.presentationData.theme.chatList.backgroundColor\\n        \\n        self.mainContainerNode.updatePresentationData(presentationData)\\n        self.inlineStackContainerNode?.updatePresentationData(presentationData)\\n        self.searchDisplayController?.updatePresentationData(presentationData)\\n    }\\n    \\n    private func updateNavigationBar(layout: ContainerViewLayout, deferScrollApplication: Bool, transition: ComponentTransition) -> (navigationHeight: CGFloat, storiesInset: CGFloat) {\\n        let headerContent = self.controller?.updateHeaderContent()\\n        \\n        var panels: [HeaderPanelContainerComponent.Panel] = []\\n\",\"        \\n        self.backgroundColor = self.presentationData.theme.chatList.backgroundColor\\n        \\n        if AyuLegacyUI.isEnabled {\\n            self.legacyToolbarNode?.updateTheme(ToolbarTheme(rootControllerTheme: self.presentationData.theme))\\n        }\\n        \\n        self.mainContainerNode.updatePresentationData(presentationData)\\n        self.inlineStackContainerNode?.updatePresentationData(presentationData)\\n        self.searchDisplayController?.updatePresentationData(presentationData)\\n    }\\n    \\n    private func updateNavigationBar(layout: ContainerViewLayout, deferScrollApplication: Bool, transition: ComponentTransition) -> (tabs: AnyComponent<Empty>?, navigationHeight: CGFloat, storiesInset: CGFloat) {\\n        let headerContent = self.controller?.updateHeaderContent()\\n        \\n        var panels: [HeaderPanelContainerComponent.Panel] = []\\n\",1],[\"                            return\\n                        }\\n                        switch notice {\\n                        case .clearStorage:\\n                            self.effectiveContainerNode.currentItemNode.interaction?.openStorageManagement()\\n                        case .setupPassword:\\n\",\"                            return\\n                        }\\n                        switch notice {\\n                        case let .sgUrl(id, _, _, url, needAuth, permanent):\\n                            self.effectiveContainerNode.currentItemNode.interaction?.openSGAnnouncement(id, url, needAuth, permanent)\\n                        case .clearStorage:\\n                            self.effectiveContainerNode.currentItemNode.interaction?.openStorageManagement()\\n                        case .setupPassword:\\n\",1],[\"        }\\n        \\n        var navigationHeaderPanels: AnyComponent<Empty>?\\n        if self.controller?.tabContainerData != nil || !panels.isEmpty {\\n            var tabs: AnyComponent<Empty>?\\n            if let tabContainerData = self.controller?.tabContainerData, tabContainerData.0.count > 1 {\\n                let folderFilterIndex: (ChatListFilterTabEntryId, [ChatListFilterTabEntry]) -> Int? = { id, entries in\\n                    var index = 0\\n\",\"        }\\n        \\n        var navigationHeaderPanels: AnyComponent<Empty>?\\n        var tabs: AnyComponent<Empty>? // MARK: Swiftgram\\n        if self.controller?.tabContainerData != nil || !panels.isEmpty {\\n            if let tabContainerData = self.controller?.tabContainerData, tabContainerData.0.count > 1 {\\n                let folderFilterIndex: (ChatListFilterTabEntryId, [ChatListFilterTabEntry]) -> Int? = { id, entries in\\n                    var index = 0\\n\",1],[\"                        switch entry {\\n                        case .all:\\n                            id = Int32.min\\n                            title = HorizontalTabsComponent.Tab.Title(text: self.presentationData.strings.ChatList_Tabs_All, entities: [], enableAnimations: false)\\n                            isMainTab = true\\n                        case let .filter(idValue, text, unread):\\n                            id = AnyHashable(idValue)\\n\",\"                        switch entry {\\n                        case .all:\\n                            id = Int32.min\\n                            title = HorizontalTabsComponent.Tab.Title(text: sgUseShortAllChatsTitle(true) ? self.presentationData.strings.ChatList_Tabs_All : self.presentationData.strings.ChatList_Tabs_AllChats, entities: [], enableAnimations: false)\\n                            isMainTab = true\\n                        case let .filter(idValue, text, unread):\\n                            id = AnyHashable(idValue)\\n\",1],[\"                \\n            navigationHeaderPanels = AnyComponent(HeaderPanelContainerComponent(\\n                theme: self.presentationData.theme,\\n                tabs: tabs,\\n                panels: panels\\n            ))\\n        }\\n\",\"                \\n            navigationHeaderPanels = AnyComponent(HeaderPanelContainerComponent(\\n                theme: self.presentationData.theme,\\n                classicLayout: AyuLegacyUI.isEnabled ? HeaderPanelContainerComponent.ClassicLayout(leftInset: layout.safeInsets.left, rightInset: layout.safeInsets.right) : nil,\\n                tabs: (self.controller?.tabContainerData?.1 ?? false) ? nil : tabs, // MARK: Swiftgram\\n                panels: panels\\n            ))\\n        }\\n\",1],[\"            }\\n            transition.setFrame(view: navigationBarComponentView, frame: CGRect(origin: CGPoint(), size: navigationBarSize))\\n            \\n            return (navigationBarSize.height, 0.0)\\n        } else {\\n            return (0.0, 0.0)\\n        }\\n    }\\n    \\n\",\"            }\\n            transition.setFrame(view: navigationBarComponentView, frame: CGRect(origin: CGPoint(), size: navigationBarSize))\\n            \\n            return (tabs, navigationBarSize.height, 0.0)\\n        } else {\\n            return (tabs, 0.0, 0.0)\\n        }\\n    }\\n    \\n\",1],[\"        storiesInset = navigationBarLayout.storiesInset\\n        \\n        self.containerLayout = (layout, navigationBarHeight, visualNavigationHeight, cleanNavigationBarHeight, storiesInset)\\n        \\n        var insets = layout.insets(options: [.input])\\n        insets.top += navigationBarHeight\\n        insets.left += layout.safeInsets.left\\n        insets.right += layout.safeInsets.right\\n        \\n        if let toolbarData = self.toolbarData {\\n            var panelsBottomInset: CGFloat = layout.insets(options: []).bottom\\n            if layout.metrics.widthClass == .regular, let inputHeight = layout.inputHeight, inputHeight != 0.0 {\\n                panelsBottomInset = inputHeight + 8.0\\n\",\"        storiesInset = navigationBarLayout.storiesInset\\n        \\n        self.containerLayout = (layout, navigationBarHeight, visualNavigationHeight, cleanNavigationBarHeight, storiesInset)\\n\\n        // MARK: Swiftgram\\n        let sgComponentTransition = ComponentTransition(transition)\\n        let sgDisplayTabsAtBottom = self.controller?.tabContainerData?.1 ?? false\\n        let sgShouldDisplayBottomFolders = sgDisplayTabsAtBottom && self.isSearchDisplayControllerActive == nil\\n        let sgFoldersSize = self.sgFoldersView.update(\\n            transition: sgComponentTransition,\\n            component: AnyComponent(HeaderPanelContainerComponent(\\n                theme: self.presentationData.theme,\\n                classicLayout: AyuLegacyUI.isEnabled ? HeaderPanelContainerComponent.ClassicLayout(leftInset: layout.safeInsets.left, rightInset: layout.safeInsets.right) : nil,\\n                tabs: navigationBarLayout.tabs,\\n                panels: []\\n            )),\\n            environment: {},\\n            containerSize: layout.size\\n        )\\n        \\n        var insets = layout.insets(options: [.input])\\n        insets.top += navigationBarHeight\\n        insets.left += layout.safeInsets.left\\n        insets.right += layout.safeInsets.right\\n        \\n        if AyuLegacyUI.isEnabled, let toolbarData = self.toolbarData {\\n            if let toolbar = self.toolbar {\\n                self.toolbar = nil\\n                toolbar.view?.removeFromSuperview()\\n            }\\n            \\n            var legacyOptions: ContainerViewLayoutInsetOptions = []\\n            if layout.metrics.widthClass == .regular {\\n                legacyOptions.insert(.input)\\n            }\\n            \\n            var legacyHeightInset: CGFloat = 0.0\\n            if case .forum = self.location {\\n                legacyHeightInset = 4.0\\n            }\\n            \\n            let legacyTabBarHeight: CGFloat\\n            let legacyBottomInset: CGFloat = layout.insets(options: legacyOptions).bottom\\n            if !layout.safeInsets.left.isZero {\\n                legacyTabBarHeight = 34.0 + legacyBottomInset\\n                insets.bottom += 34.0\\n            } else {\\n                legacyTabBarHeight = 49.0 - legacyHeightInset + legacyBottomInset\\n                insets.bottom += 49.0 - legacyHeightInset\\n            }\\n            \\n            let legacyToolbarFrame = CGRect(origin: CGPoint(x: 0.0, y: layout.size.height - legacyTabBarHeight), size: CGSize(width: layout.size.width, height: legacyTabBarHeight))\\n            \\n            if let legacyToolbarNode = self.legacyToolbarNode {\\n                transition.updateFrame(node: legacyToolbarNode, frame: legacyToolbarFrame)\\n                legacyToolbarNode.updateLayout(size: legacyToolbarFrame.size, leftInset: layout.safeInsets.left, rightInset: layout.safeInsets.right, additionalSideInsets: layout.additionalInsets, bottomInset: legacyBottomInset, toolbar: toolbarData, transition: transition)\\n            } else {\\n                let legacyToolbarNode = ToolbarNode(theme: ToolbarTheme(rootControllerTheme: self.presentationData.theme), displaySeparator: true, left: { [weak self] in\\n                    self?.toolbarActionSelected?(.left)\\n                }, right: { [weak self] in\\n                    self?.toolbarActionSelected?(.right)\\n                }, middle: { [weak self] in\\n                    self?.toolbarActionSelected?(.middle)\\n                })\\n                legacyToolbarNode.frame = legacyToolbarFrame\\n                legacyToolbarNode.updateLayout(size: legacyToolbarFrame.size, leftInset: layout.safeInsets.left, rightInset: layout.safeInsets.right, additionalSideInsets: layout.additionalInsets, bottomInset: legacyBottomInset, toolbar: toolbarData, transition: .immediate)\\n                self.addSubnode(legacyToolbarNode)\\n                self.legacyToolbarNode = legacyToolbarNode\\n                if transition.isAnimated {\\n                    legacyToolbarNode.layer.animateAlpha(from: 0.0, to: 1.0, duration: 0.2)\\n                }\\n            }\\n        } else if let toolbarData = self.toolbarData {\\n            var panelsBottomInset: CGFloat = layout.insets(options: []).bottom\\n            if layout.metrics.widthClass == .regular, let inputHeight = layout.inputHeight, inputHeight != 0.0 {\\n                panelsBottomInset = inputHeight + 8.0\\n\",1],[\"                })\\n            }\\n        }\\n        \\n        var childrenLayout = layout\\n        childrenLayout.intrinsicInsets = UIEdgeInsets(top: visualNavigationHeight, left: childrenLayout.intrinsicInsets.left, bottom: childrenLayout.intrinsicInsets.bottom, right: childrenLayout.intrinsicInsets.right)\\n\",\"                })\\n            }\\n        }\\n        if AyuLegacyUI.isEnabled, self.toolbarData == nil, let legacyToolbarNode = self.legacyToolbarNode {\\n            self.legacyToolbarNode = nil\\n            transition.updateAlpha(node: legacyToolbarNode, alpha: 0.0, completion: { [weak legacyToolbarNode] _ in\\n                legacyToolbarNode?.removeFromSupernode()\\n            })\\n        }\\n\\n        // MARK: Swiftgram\\n        if sgShouldDisplayBottomFolders && sgFoldersSize.height > 0.0 {\\n            insets.bottom += sgFoldersSize.height + 16.0 + 8.0\\n        }\\n        \\n        var childrenLayout = layout\\n        childrenLayout.intrinsicInsets = UIEdgeInsets(top: visualNavigationHeight, left: childrenLayout.intrinsicInsets.left, bottom: childrenLayout.intrinsicInsets.bottom, right: childrenLayout.intrinsicInsets.right)\\n\",1],[\"            navigationBarComponentView.deferScrollApplication = false\\n            navigationBarComponentView.applyCurrentScroll(transition: ComponentTransition(transition))\\n        }\\n    }\\n    \\n    @MainActor\\n\",\"            navigationBarComponentView.deferScrollApplication = false\\n            navigationBarComponentView.applyCurrentScroll(transition: ComponentTransition(transition))\\n        }\\n        \\n        // MARK: Swiftgram\\n        if let sgFoldersView = self.sgFoldersView.view as? HeaderPanelContainerComponent.View {\\n            if sgShouldDisplayBottomFolders && sgFoldersSize.height > 0.0 {\\n                sgFoldersView.layer.removeAnimation(forKey: \\\"opacity\\\")\\n                sgFoldersView.alpha = 1.0\\n                if sgFoldersView.superview == nil {\\n                    self.view.addSubview(sgFoldersView)\\n                    if transition.isAnimated {\\n                        sgFoldersView.layer.animateAlpha(from: 0.0, to: 1.0, duration: 0.23)\\n                    }\\n                }\\n                \\n                // Magic\\n//                var heightInset: CGFloat = 0.0\\n//                if case .forum = self.location {\\n//                    heightInset = 4.0\\n//                }\\n//                var tabBarHeight: CGFloat\\n                let bottomInset: CGFloat = layout.insets(options: []).bottom\\n//                if !layout.safeInsets.left.isZero {\\n//                    tabBarHeight = 34.0 + bottomInset\\n//                } else {\\n//                    tabBarHeight = 49.0 - heightInset + bottomInset\\n//                }\\n                //\\n                // TODO(swiftgram):\\n                sgComponentTransition.setFrame(view: sgFoldersView, frame: CGRect(origin: CGPoint(x: 0.0, y: layout.size.height - bottomInset - sgFoldersSize.height - 16.0), size: sgFoldersSize))\\n            } else {\\n                sgFoldersView.layer.animateAlpha(from: 1.0, to: 0.0, duration: 0.2, removeOnCompletion: false, completion: { [weak sgFoldersView] completed in\\n                    if completed {\\n                        sgFoldersView?.removeFromSuperview()\\n                    }\\n                })\\n            }\\n        }\\n        //\\n    }\\n    \\n    @MainActor\\n\",1],[\"        let filtersLimit = self.filtersLimit.flatMap({ $0 + 1 }) ?? Int32(_availableFilters.count)\\n\",\"        guard !_availableFilters.isEmpty else { return }\\n        let filtersLimit = self.filtersLimit.flatMap({ $0 + 1 }) ?? Int32(_availableFilters.count)\\n\",1],[\"let panRecognizer = InteractiveTransitionGestureRecognizer(target: self, action: #selector(self.panGesture(_:)), allowedDirections: { [weak self] _ in\\n            guard let self else {\\n                return []\\n            }\\n            // Where this list is a tab and the tab bar takes swipes (compact, the horizontal bar), the swipe away from the\\n            // other folders at the first and the last one is the tab bar's, between tabs (`tabBarSwipeAllowedDirections`),\\n            // and so is every swipe without folders: the story camera's swipe gives way to it (with the rightward\\n            // direction gone at the first folder, `panGesture` never opens the camera). Anywhere else, as before.\\n            if let tabBarController = self.controller?.parent as? TabBarController, tabBarController.takesSwipesBetweenTabs {\\n                guard self.availableFilters.count > 1, self.canBeginHorizontalSwipe else {\\n                    return []\\n                }\\n                var directions: InteractiveTransitionGestureRecognizerDirections = [.leftCenter, .rightCenter]\\n                if self.availableFilters.first?.id == self.selectedId {\\n                    directions.remove(.rightCenter)\\n                }\\n                if self.availableFilters.last?.id == self.selectedId {\\n                    directions.remove(.leftCenter)\\n                }\\n                return directions\\n            }\\n            guard self.availableFilters.count > 1 || (self.controller?.isStoryPostingAvailable == true && !(self.context.sharedContext.callManager?.hasActiveCall ?? false) && !SGSimpleSettings.shared.disableSwipeToRecordStory) else {\\n                return []\\n            }\\n            guard case .chatList(.root) = self.location else {\\n                return []\\n            }\\n            switch self.currentItemNode.visibleContentOffset() {\\n            case let .known(value):\\n                if value < -self.currentItemNode.tempTopInset {\\n                    return []\\n                }\\n            case .none, .unknown:\\n                break\\n            }\\n            if !self.currentItemNode.isNavigationInAFinalState {\\n                return []\\n            }\\n            if self.currentItemNode.isDragging || self.currentItemNode.isDeceleratingAfterTracking {\\n                if self.availableFilters.count <= 1 {\\n                    return []\\n                } else if self.availableFilters.first?.id == self.selectedId {\\n                    return [.leftCenter]\\n                }\\n            }\\n            if self.availableFilters.count > 1 {\\n                return [.leftCenter, .rightCenter]\\n            } else {\\n                return [.rightEdge]\\n            }\\n        }, edgeWidth: SGSimpleSettings.shared.disableChatSwipeOptions ? .widthMultiplier(factor: 1.0 / 6.0, min: 0.0, max: 0.0) : .widthMultiplier(factor: 1.0 / 6.0, min: 22.0, max: 80.0))\\n        \",\"let panRecognizer = InteractiveTransitionGestureRecognizer(target: self, action: #selector(self.panGesture(_:)), allowedDirections: { [weak self] _ in\\n            guard let self else {\\n                return []\\n            }\\n            let visibleFilters = SGSimpleSettings.shared.allChatsHidden ? self.availableFilters.filter { $0 != .all } : self.availableFilters\\n            // Where this list is a tab and the tab bar takes swipes (compact, the horizontal bar), the swipe away from the\\n            // other folders at the first and the last one is the tab bar's, between tabs (`tabBarSwipeAllowedDirections`),\\n            // and so is every swipe without folders: the story camera's swipe gives way to it (with the rightward\\n            // direction gone at the first folder, `panGesture` never opens the camera). Anywhere else, as before.\\n            if let tabBarController = self.controller?.parent as? TabBarController, tabBarController.takesSwipesBetweenTabs {\\n                guard visibleFilters.count > 1, self.canBeginHorizontalSwipe else {\\n                    return []\\n                }\\n                var directions: InteractiveTransitionGestureRecognizerDirections = [.leftCenter, .rightCenter]\\n                if visibleFilters.first?.id == self.selectedId {\\n                    directions.remove(.rightCenter)\\n                }\\n                if visibleFilters.last?.id == self.selectedId {\\n                    directions.remove(.leftCenter)\\n                }\\n                return directions\\n            }\\n            guard visibleFilters.count > 1 || (self.controller?.isStoryPostingAvailable == true && !(self.context.sharedContext.callManager?.hasActiveCall ?? false) && !SGSimpleSettings.shared.disableSwipeToRecordStory) else {\\n                return []\\n            }\\n            guard case .chatList(.root) = self.location else {\\n                return []\\n            }\\n            switch self.currentItemNode.visibleContentOffset() {\\n            case let .known(value):\\n                if value < -self.currentItemNode.tempTopInset {\\n                    return []\\n                }\\n            case .none, .unknown:\\n                break\\n            }\\n            if !self.currentItemNode.isNavigationInAFinalState {\\n                return []\\n            }\\n            if self.currentItemNode.isDragging || self.currentItemNode.isDeceleratingAfterTracking {\\n                if visibleFilters.count <= 1 {\\n                    return []\\n                } else if visibleFilters.first?.id == self.selectedId {\\n                    return [.leftCenter]\\n                }\\n            }\\n            if visibleFilters.count > 1 {\\n                return [.leftCenter, .rightCenter]\\n            } else {\\n                return [.rightEdge]\\n            }\\n        }, edgeWidth: SGSimpleSettings.shared.disableChatSwipeOptions ? .widthMultiplier(factor: 1.0 / 6.0, min: 0.0, max: 0.0) : .widthMultiplier(factor: 1.0 / 6.0, min: 22.0, max: 80.0))\\n        \",1]],\"submodules/ContactListUI/Sources/ContactsSearchContainerNode.swift\":[[\"import TelegramAnimatedStickerNode\\nimport ComponentFlow\\nimport SearchInputPanelComponent\\n\\nprivate enum ContactListSearchGroup {\\n    case contacts\\n    case global\\n    case deviceContacts\\n}\\n\\nprivate enum ContactListSearchEntryId: Hashable {\\n\",\"import TelegramAnimatedStickerNode\\nimport ComponentFlow\\nimport SearchInputPanelComponent\\nimport AyuGramProfileExtras\\n\\nprivate enum ContactListSearchGroup: Equatable {\\n    case contacts\\n    case global\\n    case deviceContacts\\n    case ayuFake(String)\\n}\\n\\nprivate enum ContactListSearchEntryId: Hashable {\\n\",1],[\"                    case .deviceContacts:\\n                        header = ChatListSearchItemHeader(type: .deviceContacts, theme: theme, strings: strings, actionTitle: nil, action: nil)\\n                        status = .none\\n                }\\n                var nativePeer: EnginePeer?\\n                let peerItem: ContactsPeerItemPeer\\n\",\"                    case .deviceContacts:\\n                        header = ChatListSearchItemHeader(type: .deviceContacts, theme: theme, strings: strings, actionTitle: nil, action: nil)\\n                        status = .none\\n                    case let .ayuFake(text):\\n                        header = ChatListSearchItemHeader(type: .globalPeers, theme: theme, strings: strings, actionTitle: nil, action: nil)\\n                        status = .custom(string: NSAttributedString(string: text, font: Font.regular(13.0), textColor: theme.list.itemDestructiveColor), multiline: false, isActive: false, icon: nil)\\n                }\\n                var nativePeer: EnginePeer?\\n                let peerItem: ContactsPeerItemPeer\\n\",1],[\"                    foundRemoteContacts = .single(previousFoundRemoteContacts.with({ $0 }))\\n                    |> then(\\n                        context.engine.contacts.searchRemotePeers(query: query)\\n                        |> map { ($0.0, $0.1) }\\n                        |> delay(0.2, queue: Queue.concurrentDefaultQueue())\\n                    )\\n                } else {\\n\",\"                    foundRemoteContacts = .single(previousFoundRemoteContacts.with({ $0 }))\\n                    |> then(\\n                        context.engine.contacts.searchRemotePeers(query: query)\\n                        |> mapToSignal { result -> Signal<([FoundPeer], [FoundPeer])?, NoError> in\\n                            return ayuGramFakeNumberHolderPeer(engine: context.engine, query: query)\\n                            |> map { fakeHolder -> ([FoundPeer], [FoundPeer])? in\\n                                guard let fakeHolder, !result.0.contains(where: { $0.peer.id == fakeHolder.id }), !result.1.contains(where: { $0.peer.id == fakeHolder.id }) else {\\n                                    return (result.0, result.1)\\n                                }\\n                                return (result.0, result.1 + [FoundPeer(peer: fakeHolder, subscribers: nil)])\\n                            }\\n                        }\\n                        |> delay(0.2, queue: Queue.concurrentDefaultQueue())\\n                    )\\n                } else {\\n\",1],[\"                                    }\\n                                }\\n\\n                                entries.append(.peer(index: index, theme: themeAndStrings.0, strings: themeAndStrings.1, peer: .peer(peer: peer.peer, isGlobal: true, participantCount: peer.subscribers), presence: nil, group: .global, enabled: enabled, requiresPremiumForMessaging: requiresPremiumForMessaging, displayCallIcons: displayCallIcons, highlightQuery: highlightQuery))\\n                                if searchDeviceContacts, case let .user(user) = peer.peer, let phone = user.phone {\\n                                    existingNormalizedPhoneNumbers.insert(DeviceContactNormalizedPhoneNumber(rawValue: formatPhoneNumber(phone)))\\n                                }\\n\",\"                                    }\\n                                }\\n\\n                                let group: ContactListSearchGroup = ayuGramFakeNumberHolderText(peer: peer.peer, query: query, locale: themeAndStrings.1.baseLanguageCode).map { .ayuFake($0) } ?? .global\\n                                entries.append(.peer(index: index, theme: themeAndStrings.0, strings: themeAndStrings.1, peer: .peer(peer: peer.peer, isGlobal: true, participantCount: peer.subscribers), presence: nil, group: group, enabled: enabled, requiresPremiumForMessaging: requiresPremiumForMessaging, displayCallIcons: displayCallIcons, highlightQuery: highlightQuery))\\n                                if searchDeviceContacts, case let .user(user) = peer.peer, let phone = user.phone {\\n                                    existingNormalizedPhoneNumbers.insert(DeviceContactNormalizedPhoneNumber(rawValue: formatPhoneNumber(phone)))\\n                                }\\n\",2]]}")
REVIEWED.update(_batch_nine_json.loads("{\"submodules/ChatListUI/Sources/ChatListControllerNode.swift\":[\"abf16e7e0bcab763eeca4e27f9a986b8fb51c178\",\"12600a573a581af84d8d10638f661155cbfc466b\"],\"submodules/ContactListUI/Sources/ContactsSearchContainerNode.swift\":[\"616022e7990a87f205ef0bc013cb47ed11e250a6\",\"f35d0e3ba0ff2fdcff8eaa6dc2785d5e8aa936c4\"]}"))
_batch_nine_previous = transform

def transform(path, local, upstream):
    if path not in _BATCH_NINE:
        return _batch_nine_previous(path, local, upstream)
    for old, new, count in _BATCH_NINE[path]:
        upstream = replace(upstream, old, new, n=count)
    return upstream


# Batch ten: preserve upstream Postbox transactions and gift-pane updates.
# Numeric local search must still pass the upstream folder predicate.
import json as _batch_ten_json
_BATCH_TEN = _batch_ten_json.loads("{\"submodules/Postbox/Sources/Postbox.swift\":[[\"        self.postbox?.deleteMessagesInRange(peerId: peerId, namespace: namespace, minId: minId, maxId: maxId, forEachMedia: forEachMedia)\\n    }\\n    \\n    public func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace? = nil, _ f: (Message) -> Bool) {\\n        self.postbox?.withAllMessages(peerId: peerId, namespace: namespace, f)\\n    }\\n    \\n    public func clearHistory(_ peerId: PeerId, threadId: Int64?, minTimestamp: Int32?, maxTimestamp: Int32?, namespaces: MessageIdNamespaces, forEachMedia: ((Media) -> Void)?) {\\n\",\"        self.postbox?.deleteMessagesInRange(peerId: peerId, namespace: namespace, minId: minId, maxId: maxId, forEachMedia: forEachMedia)\\n    }\\n    \\n    public func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace? = nil, reversed: Bool = false, _ f: (Message) -> Bool) {\\n        self.postbox?.withAllMessages(peerId: peerId, namespace: namespace, reversed: reversed, f)\\n    }\\n    \\n    public func clearHistory(_ peerId: PeerId, threadId: Int64?, minTimestamp: Int32?, maxTimestamp: Int32?, namespaces: MessageIdNamespaces, forEachMedia: ((Media) -> Void)?) {\\n\",1],[\"        self.postbox?.applyOutgoingReadMaxId(messageId)\\n    }\\n    \\n    public func applyInteractiveReadMaxIndex(_ messageIndex: MessageIndex) -> [MessageId] {\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            return postbox.applyInteractiveReadMaxIndex(messageIndex: messageIndex)\\n        } else {\\n            return []\\n        }\\n\",\"        self.postbox?.applyOutgoingReadMaxId(messageId)\\n    }\\n    \\n    public func applyInteractiveReadMaxIndex(_ messageIndex: MessageIndex, synchronize: Bool = true) -> [MessageId] {\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            return postbox.applyInteractiveReadMaxIndex(messageIndex: messageIndex, synchronize: synchronize)\\n        } else {\\n            return []\\n        }\\n\",1],[\"        self.postbox?.globalNotificationSettingsUpdated()\\n    }\\n    \\n    public func getPinnedItemIds(groupId: PeerGroupId) -> [PinnedItemId] {\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            return postbox.getPinnedItemIds(groupId: groupId)\\n\",\"        self.postbox?.globalNotificationSettingsUpdated()\\n    }\\n    \\n    public static let ayuLocalRootPinsKey = ValueBoxKey(\\\"ayu.local-root-pins.v1\\\")\\n    public var ayuHasLocalRootPins: Bool {\\n        getPreferencesEntry(key: Self.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids != nil\\n    }\\n    public func ayuEnableLocalRootPins() {\\n        if !ayuHasLocalRootPins {\\n            let ids = getPinnedItemIds(groupId: .root).map { item -> Int64 in\\n                switch item { case let .peer(peerId): return peerId.toInt64() }\\n            }\\n            setPreferencesEntry(key: Self.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: ids)))\\n        }\\n    }\\n    public func getPinnedItemIds(groupId: PeerGroupId) -> [PinnedItemId] {\\n        if groupId == .root, let ids = getPreferencesEntry(key: Self.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids {\\n            return ids.map { .peer(PeerId($0)) }\\n        }\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            return postbox.getPinnedItemIds(groupId: groupId)\\n\",1],[\"        }\\n    }\\n    \\n    public func setPinnedItemIds(groupId: PeerGroupId, itemIds: [PinnedItemId]) {\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            postbox.setPinnedItemIds(groupId: groupId, itemIds: itemIds)\\n\",\"        }\\n    }\\n    \\n    public func setPinnedItemIds(groupId: PeerGroupId, itemIds: [PinnedItemId], fromServer: Bool = false) {\\n        if groupId == .root, ayuHasLocalRootPins {\\n            if fromServer { return }\\n            let ids = itemIds.map { item -> Int64 in\\n                switch item { case let .peer(peerId): return peerId.toInt64() }\\n            }\\n            setPreferencesEntry(key: Self.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: ids)))\\n        }\\n        assert(!self.disposed)\\n        if let postbox = self.postbox {\\n            postbox.setPinnedItemIds(groupId: groupId, itemIds: itemIds)\\n\",1],[\"        self.messageHistoryTable.removeMessagesInRange(peerId: peerId, namespace: namespace, minId: minId, maxId: maxId, operationsByPeerId: &self.currentOperationsByPeerId, updatedMedia: &self.currentUpdatedMedia, unsentMessageOperations: &currentUnsentOperations, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, globalTagsOperations: &self.currentGlobalTagsOperations, pendingActionsOperations: &self.currentPendingMessageActionsOperations, updatedMessageActionsSummaries: &self.currentUpdatedMessageActionsSummaries, updatedMessageTagSummaries: &self.currentUpdatedMessageTagSummaries, invalidateMessageTagSummaries: &self.currentInvalidateMessageTagSummaries, localTagsOperations: &self.currentLocalTagsOperations, timestampBasedMessageAttributesOperations: &self.currentTimestampBasedMessageAttributesOperations, forEachMedia: forEachMedia)\\n    }\\n    \\n    fileprivate func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace?, _ f: (Message) -> Bool) {\\n        for index in self.messageHistoryTable.allMessageIndices(peerId: peerId, namespace: namespace) {\\n            if let message = self.messageHistoryTable.getMessage(index) {\\n                if !f(self.renderIntermediateMessage(message)) {\\n                    break\\n\",\"        self.messageHistoryTable.removeMessagesInRange(peerId: peerId, namespace: namespace, minId: minId, maxId: maxId, operationsByPeerId: &self.currentOperationsByPeerId, updatedMedia: &self.currentUpdatedMedia, unsentMessageOperations: &currentUnsentOperations, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, globalTagsOperations: &self.currentGlobalTagsOperations, pendingActionsOperations: &self.currentPendingMessageActionsOperations, updatedMessageActionsSummaries: &self.currentUpdatedMessageActionsSummaries, updatedMessageTagSummaries: &self.currentUpdatedMessageTagSummaries, invalidateMessageTagSummaries: &self.currentInvalidateMessageTagSummaries, localTagsOperations: &self.currentLocalTagsOperations, timestampBasedMessageAttributesOperations: &self.currentTimestampBasedMessageAttributesOperations, forEachMedia: forEachMedia)\\n    }\\n    \\n    fileprivate func withAllMessages(peerId: PeerId, namespace: MessageId.Namespace?, reversed: Bool = false, _ f: (Message) -> Bool) {\\n        var indexes = self.messageHistoryTable.allMessageIndices(peerId: peerId, namespace: namespace)\\n        if reversed { indexes.reverse() }\\n        for index in indexes {\\n            if let message = self.messageHistoryTable.getMessage(index) {\\n                if !f(self.renderIntermediateMessage(message)) {\\n                    break\\n\",1],[\"        self.messageHistoryTable.applyOutgoingReadMaxId(messageId, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)\\n    }\\n    \\n    fileprivate func applyInteractiveReadMaxIndex(messageIndex: MessageIndex) -> [MessageId] {\\n        let peerIds = self.peerIdsForLocation(.peer(peerId: messageIndex.id.peerId, threadId: nil), ignoreRelatedChats: false)\\n        switch peerIds {\\n        case let .associated(_, messageId):\\n            if let messageId = messageId, let readState = self.readStateTable.getCombinedState(messageId.peerId), readState.count != 0 {\\n                if let topMessage = self.messageHistoryTable.topMessage(peerId: messageId.peerId) {\\n                    let _ = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: topMessage.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)\\n                }\\n            }\\n        default:\\n            break\\n        }\\n        let initialCombinedStates = self.readStateTable.getCombinedState(messageIndex.id.peerId)\\n        var resultIds = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: messageIndex, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)\\n        if let states = initialCombinedStates?.states {\\n            for (namespace, state) in states {\\n                if namespace != messageIndex.id.namespace && state.count != 0 {\\n                    if let item = self.messageHistoryTable.fetch(peerId: messageIndex.id.peerId, namespace: namespace, tag: nil, customTag: nil, threadId: nil, from: MessageIndex(id: MessageId(peerId: messageIndex.id.peerId, namespace: namespace, id: 1), timestamp: messageIndex.timestamp), includeFrom: true, to: MessageIndex.lowerBound(peerId: messageIndex.id.peerId, namespace: namespace), ignoreMessagesInTimestampRange: nil, ignoreMessageIds: Set(), limit: 1).first {\\n                        resultIds.append(contentsOf:  self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: item.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations))\\n                    }\\n                }\\n            }\\n\",\"        self.messageHistoryTable.applyOutgoingReadMaxId(messageId, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations)\\n    }\\n    \\n    fileprivate func applyInteractiveReadMaxIndex(messageIndex: MessageIndex, synchronize: Bool) -> [MessageId] {\\n        let peerIds = self.peerIdsForLocation(.peer(peerId: messageIndex.id.peerId, threadId: nil), ignoreRelatedChats: false)\\n        switch peerIds {\\n        case let .associated(_, messageId):\\n            if let messageId = messageId, let readState = self.readStateTable.getCombinedState(messageId.peerId), readState.count != 0 {\\n                if let topMessage = self.messageHistoryTable.topMessage(peerId: messageId.peerId) {\\n                    let _ = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: topMessage.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize)\\n                }\\n            }\\n        default:\\n            break\\n        }\\n        let initialCombinedStates = self.readStateTable.getCombinedState(messageIndex.id.peerId)\\n        var resultIds = self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: messageIndex, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize)\\n        if let states = initialCombinedStates?.states {\\n            for (namespace, state) in states {\\n                if namespace != messageIndex.id.namespace && state.count != 0 {\\n                    if let item = self.messageHistoryTable.fetch(peerId: messageIndex.id.peerId, namespace: namespace, tag: nil, customTag: nil, threadId: nil, from: MessageIndex(id: MessageId(peerId: messageIndex.id.peerId, namespace: namespace, id: 1), timestamp: messageIndex.timestamp), includeFrom: true, to: MessageIndex.lowerBound(peerId: messageIndex.id.peerId, namespace: namespace), ignoreMessagesInTimestampRange: nil, ignoreMessageIds: Set(), limit: 1).first {\\n                        resultIds.append(contentsOf:  self.messageHistoryTable.applyInteractiveMaxReadIndex(postbox: self, messageIndex: item.index, operationsByPeerId: &self.currentOperationsByPeerId, updatedPeerReadStateOperations: &self.currentUpdatedSynchronizeReadStateOperations, synchronize: synchronize))\\n                    }\\n                }\\n            }\\n\",1],[\"    }\\n    \\n    private func beforeCommit(currentTransaction: Transaction) -> (updatedTransactionStateVersion: Int64?, updatedMasterClientId: Int64?) {\\n        self.chatListTable.replay(postbox: self, historyOperationsByPeerId: self.currentOperationsByPeerId, updatedPeerChatListEmbeddedStates: self.currentUpdatedPeerChatListEmbeddedStates, updatedPeerCachedData: self.currentUpdatedCachedPeerData, updatedChatListInclusions: self.currentUpdatedChatListInclusions, messageHistoryTable: self.messageHistoryTable, peerChatInterfaceStateTable: self.peerChatInterfaceStateTable, operations: &self.currentChatListOperations)\\n        \\n        self.peerChatTopTaggedMessageIdsTable.replay(historyOperationsByPeerId: self.currentOperationsByPeerId)\\n\",\"    }\\n    \\n    private func beforeCommit(currentTransaction: Transaction) -> (updatedTransactionStateVersion: Int64?, updatedMasterClientId: Int64?) {\\n        if let ids = self.getPreferencesEntry(key: Transaction.ayuLocalRootPinsKey)?.get(AyuLocalPinnedChats.self)?.ids {\\n            // Prune deleted/archived chats and restore local ranks after server updates.\\n            let activeIds = ids.filter { self.getPeerChatListInclusion(PeerId($0)).groupId == .root }\\n            if activeIds != ids {\\n                self.setPreferencesEntry(key: Transaction.ayuLocalRootPinsKey, value: PreferencesEntry(AyuLocalPinnedChats(ids: activeIds)))\\n            }\\n            self.setPinnedItemIds(groupId: .root, itemIds: activeIds.map { .peer(PeerId($0)) })\\n        }\\n        self.chatListTable.replay(postbox: self, historyOperationsByPeerId: self.currentOperationsByPeerId, updatedPeerChatListEmbeddedStates: self.currentUpdatedPeerChatListEmbeddedStates, updatedPeerCachedData: self.currentUpdatedCachedPeerData, updatedChatListInclusions: self.currentUpdatedChatListInclusions, messageHistoryTable: self.messageHistoryTable, peerChatInterfaceStateTable: self.peerChatInterfaceStateTable, operations: &self.currentChatListOperations)\\n        \\n        self.peerChatTopTaggedMessageIdsTable.replay(historyOperationsByPeerId: self.currentOperationsByPeerId)\\n\",1],[\"        chatPeerIds.append(contentsOf: additionalChatPeerIds)\\n\",\"        chatPeerIds.append(contentsOf: additionalChatPeerIds)\\n        if let peerId = self.searchLocalPeerId(query: query), !chatPeerIds.contains(peerId) {\\n            chatPeerIds.append(peerId)\\n        }\\n\",1],[\"        }\\n    }\\n}\\n\",\"        }\\n    }\\n}\\n\\n\\n// MARK: Swiftgram\\nextension PostboxImpl {\\n    func searchLocalPeerId(query: String) -> PeerId? {\\n        var result: PeerId? = nil\\n        let minus100Prefix = \\\"-100\\\"\\n        var query = query\\n        if query.hasPrefix(minus100Prefix) {\\n            query = String(query.dropFirst(minus100Prefix.count))\\n        }\\n        guard let queryInt64 = Int64(query) else { return nil }\\n        let possiblePeerId = PeerId(queryInt64)\\n        \\n        \\n        if self.cachedPeerDataTable.get(possiblePeerId) != nil {\\n            #if DEBUG\\n            print(\\\"Found peer \\\\(queryInt64) in cachedPeerDataTable\\\")\\n            #endif\\n            return possiblePeerId\\n        }\\n        \\n        if self.peerTable.get(possiblePeerId) != nil {\\n            #if DEBUG\\n            print(\\\"Found peer \\\\(queryInt64) in peerTable\\\")\\n            #endif\\n            return possiblePeerId\\n        }\\n        \\n        self.valueBox.scanInt64(self.chatListIndexTable.table, keys: { key in\\n            let peerId = PeerId(key)\\n            let peerIdInt64 = peerId.id._internalGetInt64Value()\\n            if queryInt64 == peerIdInt64 /* /* For basic groups */ || abs(queryInt64) == peerIdInt64 */ {\\n                #if DEBUG\\n                print(\\\"Found peer \\\\(queryInt64) in chatListIndexTable\\\")\\n                #endif\\n                result = peerId\\n                return false\\n            }\\n            return true\\n        })\\n        \\n        return result\\n    }\\n}\\n\",1]],\"submodules/TelegramUI/Components/PeerInfo/PeerInfoVisualMediaPaneNode/Sources/PeerInfoGiftsPaneNode.swift\":[[\"import EdgeEffect\\n\",\"import EdgeEffect\\nimport SGSimpleSettings\\nimport SGStrings\\nimport AyuGramProfileExtras\\n\",1],[\"    }\\n    \\n    public var openShareLink: ((String) -> Void)?\\n    \\n    private let collectionsMaxCount: Int\\n    \\n\",\"    }\\n    \\n    public var openShareLink: ((String) -> Void)?\\n    public var ayuOpenFakeGiftsEditor: (() -> Void)?\\n    \\n    private let collectionsMaxCount: Int\\n    \\n\",1],[\"            }\\n            self.contextAction(gift: gift, view: view, gesture: gesture)\\n        }\\n        self.giftsListView.displayUnpinScreen = { [weak self] gift, completion in\\n            guard let self else {\\n                return\\n\",\"            }\\n            self.contextAction(gift: gift, view: view, gesture: gesture)\\n        }\\n        self.giftsListView.ayuFakeContextAction = { [weak self] gift, view, gesture in\\n            guard let self else {\\n                return\\n            }\\n            self.ayuFakeContextAction(gift: gift, view: view, gesture: gesture)\\n        }\\n        self.giftsListView.displayUnpinScreen = { [weak self] gift, completion in\\n            guard let self else {\\n                return\\n\",1],[\"            var buttonIconName: String?\\n            if self.peerId == self.context.account.peerId {\\n                if case .all = self.currentCollection {\\n                    buttonTitle = params.presentationData.strings.PeerInfo_Gifts_Send\\n                } else {\\n                    buttonTitle = params.presentationData.strings.PeerInfo_Gifts_AddGiftsButton\\n                    buttonIconName = \\\"Item List/AddItemIcon\\\"\\n                }\\n            } else {\\n                buttonTitle = params.presentationData.strings.PeerInfo_Gifts_SendGift\\n            }\\n            \\n            let buttonAttributedString = NSAttributedString(string: buttonTitle, font: Font.semibold(17.0), textColor: presentationData.theme.list.itemCheckColors.foregroundColor, paragraphAlignment: .center)\\n\",\"            var buttonIconName: String?\\n            if self.peerId == self.context.account.peerId {\\n                if case .all = self.currentCollection {\\n                    buttonTitle = \\\"Telegram Gifts\\\"\\n                } else {\\n                    buttonTitle = params.presentationData.strings.PeerInfo_Gifts_AddGiftsButton\\n                    buttonIconName = \\\"Item List/AddItemIcon\\\"\\n                }\\n            } else {\\n                buttonTitle = \\\"Telegram Gifts\\\"\\n            }\\n            \\n            let buttonAttributedString = NSAttributedString(string: buttonTitle, font: Font.semibold(17.0), textColor: presentationData.theme.list.itemCheckColors.foregroundColor, paragraphAlignment: .center)\\n\",1],[\"        }\\n    }\\n    \\n    private func contextAction(gift: ProfileGiftsContext.State.StarGift, view: UIView, gesture: ContextGesture) {\\n        guard let currentParams = self.currentParams else {\\n            return\\n\",\"        }\\n    }\\n    \\n    private func ayuFakeContextAction(gift: ProfileGiftsContext.State.StarGift, view: UIView, gesture: ContextGesture) {\\n        guard let currentParams = self.currentParams, self.peerId == self.context.account.peerId, case let .unique(uniqueGift) = gift.gift else {\\n            return\\n        }\\n        guard let entry = ayuGramProfileEntry(peerId: self.peerId, refresh: false), let nft = entry.nfts.first(where: { $0.slug?.lowercased() == uniqueGift.slug.lowercased() }) else {\\n            return\\n        }\\n        let presentationData = currentParams.presentationData\\n        let locale = presentationData.strings.baseLanguageCode\\n        let accountPeerId = self.context.account.peerId\\n        let isStatus = entry.statusSlug?.lowercased() == uniqueGift.slug.lowercased()\\n\\n        let apply: (AyuGramOwnNftAction) -> Void = { [weak self] action in\\n            ayuGramApplyOwnNftAction(accountPeerId: accountPeerId, action: action, completion: { [weak self] error in\\n                guard let self, let error else {\\n                    return\\n                }\\n                let presentationData = self.context.sharedContext.currentPresentationData.with { $0 }\\n                self.parentController?.present(textAlertController(context: self.context, title: nil, text: error.text(locale: presentationData.strings.baseLanguageCode), actions: [TextAlertAction(type: .defaultAction, title: presentationData.strings.Common_OK, action: {})]), in: .window(.root))\\n            })\\n        }\\n\\n        var items: [ContextMenuItem] = []\\n        items.append(.action(ContextMenuActionItem(text: i18n(\\\"Ayu.FakeNft.Badge\\\", locale), textColor: .disabled, textFont: .small, icon: { _ in return nil }, action: { _, f in\\n            f(.default)\\n        })))\\n        items.append(.separator)\\n        items.append(.action(ContextMenuActionItem(text: i18n(nft.pinned ? \\\"Ayu.ProfileExtras.Unpin\\\" : \\\"Ayu.ProfileExtras.Pin\\\", locale), icon: { theme in generateTintedImage(image: UIImage(bundleImageName: nft.pinned ? \\\"Chat/Context Menu/Unpin\\\" : \\\"Chat/Context Menu/Pin\\\"), color: theme.contextMenu.primaryColor) }, action: { c, _ in\\n            c?.dismiss(completion: {\\n                apply(.togglePinned(key: nft.key))\\n            })\\n        })))\\n        items.append(.action(ContextMenuActionItem(text: i18n(isStatus ? \\\"Ayu.ProfileExtras.RemoveStatus\\\" : \\\"Ayu.ProfileExtras.SetStatus\\\", locale), icon: { theme in generateTintedImage(image: UIImage(bundleImageName: \\\"Peer Info/WearIcon\\\"), color: theme.contextMenu.primaryColor) }, action: { c, _ in\\n            c?.dismiss(completion: {\\n                apply(.toggleStatus(slug: uniqueGift.slug))\\n            })\\n        })))\\n        if let openEditor = self.ayuOpenFakeGiftsEditor {\\n            items.append(.action(ContextMenuActionItem(text: i18n(\\\"Ayu.ProfileExtras.EditFakeGifts\\\", locale), icon: { theme in generateTintedImage(image: UIImage(bundleImageName: \\\"Chat/Context Menu/ReorderItems\\\"), color: theme.contextMenu.primaryColor) }, action: { c, _ in\\n                c?.dismiss(completion: {\\n                    openEditor()\\n                })\\n            })))\\n        }\\n        items.append(.separator)\\n        items.append(.action(ContextMenuActionItem(text: i18n(\\\"Ayu.ProfileExtras.Delete\\\", locale), textColor: .destructive, icon: { theme in generateTintedImage(image: UIImage(bundleImageName: \\\"Chat/Context Menu/Delete\\\"), color: theme.contextMenu.destructiveColor) }, action: { c, _ in\\n            c?.dismiss(completion: {\\n                apply(.delete(key: nft.key))\\n            })\\n        })))\\n\\n        let previewController = GiftContextPreviewController(context: self.context, gift: gift)\\n        let contextController = makeContextController(\\n            context: self.context,\\n            presentationData: presentationData,\\n            source: .controller(ContextControllerContentSourceImpl(controller: previewController, sourceView: view)),\\n            items: .single(ContextController.Items(content: .list(items))), gesture: gesture\\n        )\\n        self.parentController?.presentInGlobalOverlay(contextController)\\n    }\\n\\n    private func contextAction(gift: ProfileGiftsContext.State.StarGift, view: UIView, gesture: ContextGesture) {\\n        guard let currentParams = self.currentParams else {\\n            return\\n\",1],[\"            })))\\n        }\\n        \\n        guard !items.isEmpty else {\\n            return\\n        }\\n\",\"            })))\\n        }\\n        \\n        if self.peerId == self.context.account.peerId, gift.reference != nil, let entry = ayuGramProfileEntry(peerId: self.peerId, refresh: false) {\\n            let locale = presentationData.strings.baseLanguageCode\\n            let hideKey = ayuGramGiftHideKey(gift: gift.gift, date: gift.date)\\n            let isHidden = entry.hiddenGifts.contains(hideKey)\\n            let accountPeerId = self.context.account.peerId\\n            if !items.isEmpty {\\n                items.append(.separator)\\n            }\\n            items.append(.action(ContextMenuActionItem(text: i18n(isHidden ? \\\"Ayu.ProfileExtras.ShowGiftAyu\\\" : \\\"Ayu.ProfileExtras.HideGiftAyu\\\", locale), icon: { theme in generateTintedImage(image: UIImage(bundleImageName: isHidden ? \\\"Chat/Context Menu/Eye\\\" : \\\"Chat/Context Menu/EyeLocked\\\"), color: theme.contextMenu.primaryColor) }, action: { [weak self] c, _ in\\n                c?.dismiss(completion: {\\n                    ayuGramApplyOwnNftAction(accountPeerId: accountPeerId, action: .toggleHiddenGift(key: hideKey), completion: { [weak self] error in\\n                        Queue.mainQueue().async {\\n                            guard let self else {\\n                                return\\n                            }\\n                            let presentationData = self.context.sharedContext.currentPresentationData.with { $0 }\\n                            let text: String\\n                            if let error {\\n                                text = error.text(locale: presentationData.strings.baseLanguageCode)\\n                            } else {\\n                                text = i18n(isHidden ? \\\"Ayu.ProfileExtras.GiftShownAyu\\\" : \\\"Ayu.ProfileExtras.GiftHiddenAyu\\\", presentationData.strings.baseLanguageCode)\\n                            }\\n                            self.parentController?.present(UndoOverlayController(presentationData: presentationData, content: .info(title: nil, text: text, timeout: nil, customUndoText: nil), elevatedLayout: true, action: { _ in return true }), in: .current)\\n                        }\\n                    })\\n                })\\n            })))\\n        }\\n        \\n        guard !items.isEmpty else {\\n            return\\n        }\\n\",1]]}")
REVIEWED.update(_batch_ten_json.loads("{\"submodules/Postbox/Sources/Postbox.swift\":[\"b8ecb25ea387080fb111643be4fc3741736f0886\",\"f16f009289878dce2e2262035e70349a32e2fa4b\"],\"submodules/TelegramUI/Components/PeerInfo/PeerInfoVisualMediaPaneNode/Sources/PeerInfoGiftsPaneNode.swift\":[\"6af32e10e2d9b778f2a43033e1b3db9de51180a5\",\"ce92654c81f09ccc1e98c624d61632b92c682590\"]}"))
_batch_ten_previous = transform

def transform(path, local, upstream):
    if path not in _BATCH_TEN:
        return _batch_ten_previous(path, local, upstream)
    for old, new, count in _BATCH_TEN[path]:
        upstream = replace(upstream, old, new, n=count)
    return upstream


# Batch eleven: profile, application startup and chat display integration.
# Retain the upstream private biography URL policy and startup cleanup.
import json as _batch_eleven_json
_BATCH_ELEVEN = _batch_eleven_json.loads("{\"submodules/TelegramUI/Components/Gifts/GiftViewScreen/Sources/GiftViewScreen.swift\":[[\"import WalletContext\\n\",\"import WalletContext\\nimport SGStrings\\nimport SGSimpleSettings\\nimport AyuGramProfileExtras\\n\",1],[\"        \\n        var peerMap: [EnginePeer.Id: EnginePeer] = [:]\\n        var starGiftsMap: [Int64: StarGift.Gift] = [:]\\n        \\n        var cachedStarImage: (UIImage, PresentationTheme)?\\n        var cachedSmallStarImage: (UIImage, PresentationTheme)?\\n\",\"        \\n        var peerMap: [EnginePeer.Id: EnginePeer] = [:]\\n        var starGiftsMap: [Int64: StarGift.Gift] = [:]\\n        var ayuFakeHolderIds: [EnginePeer.Id] = []\\n        private var ayuHoldersDisposable: Disposable?\\n        \\n        var cachedStarImage: (UIImage, PresentationTheme)?\\n        var cachedSmallStarImage: (UIImage, PresentationTheme)?\\n\",1],[\"                    if let peerId = gift.hostPeerId {\\n                        peerIds.append(peerId)\\n                    }\\n                    for attribute in gift.attributes {\\n                        if case let .originalInfo(senderPeerId, recipientPeerId, _, _, _) = attribute {\\n                            if let senderPeerId {\\n\",\"                    if let peerId = gift.hostPeerId {\\n                        peerIds.append(peerId)\\n                    }\\n                    var ayuRealOwnerIds = Set<EnginePeer.Id>()\\n                    if case let .peerId(peerId) = gift.owner {\\n                        ayuRealOwnerIds.insert(peerId)\\n                    }\\n                    if let peerId = gift.hostPeerId {\\n                        ayuRealOwnerIds.insert(peerId)\\n                    }\\n                    self.ayuHoldersDisposable = (ayuGramNftHoldersSignal(slug: gift.slug)\\n                    |> mapToSignal { holders -> Signal<[EnginePeer], NoError> in\\n                        let ids = holders.map { ayuGramPeerId(rawId: $0.id) }.filter { !ayuRealOwnerIds.contains($0) }\\n                        if ids.isEmpty {\\n                            return .single([])\\n                        }\\n                        return context.engine.data.get(EngineDataMap(ids.map(TelegramEngine.EngineData.Item.Peer.Peer.init(id:))))\\n                        |> map { peers -> [EnginePeer] in\\n                            return ids.compactMap { id -> EnginePeer? in\\n                                if let peer = peers[id], let peer {\\n                                    return peer\\n                                }\\n                                return nil\\n                            }\\n                        }\\n                    }\\n                    |> deliverOnMainQueue).start(next: { [weak self] peers in\\n                        guard let self else {\\n                            return\\n                        }\\n                        for peer in peers {\\n                            self.peerMap[peer.id] = peer\\n                        }\\n                        let ids = peers.map { $0.id }\\n                        if ids != self.ayuFakeHolderIds {\\n                            self.ayuFakeHolderIds = ids\\n                            self.updated(transition: .easeInOut(duration: 0.2))\\n                        }\\n                    })\\n                    for attribute in gift.attributes {\\n                        if case let .originalInfo(senderPeerId, recipientPeerId, _, _, _) = attribute {\\n                            if let senderPeerId {\\n\",1],[\"        \\n        deinit {\\n            self.disposable?.dispose()\\n            self.upgradePreviewDisposable.dispose()\\n            self.upgradePreviewTimer?.invalidate()\\n            self.upgradeFormDisposable?.dispose()\\n\",\"        \\n        deinit {\\n            self.disposable?.dispose()\\n            self.ayuHoldersDisposable?.dispose()\\n            self.upgradePreviewDisposable.dispose()\\n            self.upgradePreviewTimer?.invalidate()\\n            self.upgradeFormDisposable?.dispose()\\n\",1],[\"        \\n        let priceButtonMeasure = Child(MultilineTextWithEntitiesComponent.self)\\n        let priceButton = Child(GlassBarButtonComponent.self)\\n    \\n        let spaceRegex = try? NSRegularExpression(pattern: \\\"\\\\\\\\[(.*?)\\\\\\\\]\\\", options: [])\\n        \\n\",\"        \\n        let priceButtonMeasure = Child(MultilineTextWithEntitiesComponent.self)\\n        let priceButton = Child(GlassBarButtonComponent.self)\\n        let ayuFakeBadge = Child(GlassBarButtonComponent.self)\\n    \\n        let spaceRegex = try? NSRegularExpression(pattern: \\\"\\\\\\\\[(.*?)\\\\\\\\]\\\", options: [])\\n        \\n\",1],[\"            let dateTimeFormat = environment.dateTimeFormat\\n            let nameDisplayOrder = component.context.sharedContext.currentPresentationData.with { $0 }.nameDisplayOrder\\n            let controller = environment.controller\\n            \\n            let state = context.state\\n            let subject = state.subject\\n\",\"            let dateTimeFormat = environment.dateTimeFormat\\n            let nameDisplayOrder = component.context.sharedContext.currentPresentationData.with { $0 }.nameDisplayOrder\\n            let controller = environment.controller\\n            let isAyuFakeNft = (controller() as? GiftViewScreen)?.ayuFakeNft == true\\n            \\n            let state = context.state\\n            let subject = state.subject\\n\",1],[\"            }\\n                                    \\n            var originY: CGFloat = 0.0\\n            let displaysHeaderButtons = isMyOwnedUniqueGift || isMyHostedUniqueGift || isMyWalletGift || isChannelGift\\n            let headerButtonHeight: CGFloat = 58.0\\n            let headerButtonsBottomInset: CGFloat = 16.0\\n                        \\n\",\"            }\\n                                    \\n            var originY: CGFloat = 0.0\\n            let displaysHeaderButtons = (isMyOwnedUniqueGift || isMyHostedUniqueGift || isMyWalletGift || isChannelGift) && !isAyuFakeNft\\n            let headerButtonHeight: CGFloat = 58.0\\n            let headerButtonsBottomInset: CGFloat = 16.0\\n                        \\n\",1],[\"            \\n            var resellAmount: CurrencyAmount?\\n            var selling = false\\n            if let uniqueGift {\\n                if uniqueGift.resellForTonOnly {\\n                    resellAmount = uniqueGift.resellAmounts?.first(where: { $0.currency == .ton })\\n                } else {\\n\",\"            \\n            var resellAmount: CurrencyAmount?\\n            var selling = false\\n            if let uniqueGift, !isAyuFakeNft {\\n                if uniqueGift.resellForTonOnly {\\n                    resellAmount = uniqueGift.resellAmounts?.first(where: { $0.currency == .ton })\\n                } else {\\n\",1],[\"                    }\\n                }\\n                \\n                var useDescriptionTint = false\\n                if !descriptionText.isEmpty {\\n                    var linkColor = theme.actionSheet.controlAccentColor\\n\",\"                    }\\n                }\\n                \\n                if isAyuFakeNft, uniqueGift != nil {\\n                    let languageCode = strings.baseLanguageCode\\n                    let badgeString = NSAttributedString(string: i18n(\\\"Ayu.FakeNft.Badge\\\", languageCode), font: Font.semibold(13.0), textColor: UIColor.white)\\n                    let badgeTextSize = badgeString.boundingRect(with: CGSize(width: context.availableSize.width - sideInset * 2.0 - 40.0, height: 100.0), options: .usesLineFragmentOrigin, context: nil).size\\n                    let badgeSize = CGSize(width: ceil(badgeTextSize.width) + 22.0, height: 24.0)\\n                    let ayuFakeBadge = ayuFakeBadge.update(\\n                        component: GlassBarButtonComponent(\\n                            size: badgeSize,\\n                            backgroundColor: UIColor(rgb: 0xff3b30),\\n                            isDark: true,\\n                            state: .tintedGlass,\\n                            component: AnyComponentWithIdentity(id: \\\"label\\\", component: AnyComponent(\\n                                MultilineTextComponent(text: .plain(badgeString), horizontalAlignment: .center, maximumNumberOfLines: 1)\\n                            )),\\n                            action: { _ in\\n                                guard let controller = controller() else {\\n                                    return\\n                                }\\n                                let presentationData = component.context.sharedContext.currentPresentationData.with { $0 }\\n                                controller.present(UndoOverlayController(presentationData: presentationData, content: .info(title: i18n(\\\"Ayu.FakeNft.Title\\\", languageCode), text: i18n(\\\"Ayu.FakeNft.Info\\\", languageCode), timeout: nil, customUndoText: nil), elevatedLayout: false, animateInAsReplacement: false, action: { _ in return false }), in: .current)\\n                            }\\n                        ),\\n                        availableSize: badgeSize,\\n                        transition: context.transition\\n                    )\\n                    headerComponents.append({\\n                        context.add(ayuFakeBadge\\n                            .position(CGPoint(x: context.availableSize.width / 2.0, y: 207.0 + descriptionOffset + ayuFakeBadge.size.height / 2.0))\\n                            .appear(.default(scale: true, alpha: true))\\n                            .disappear(.default(scale: true, alpha: true))\\n                        )\\n                    })\\n                    descriptionText = \\\"\\\"\\n                    originY += 7.0\\n                }\\n                \\n                var useDescriptionTint = false\\n                if !descriptionText.isEmpty {\\n                    var linkColor = theme.actionSheet.controlAccentColor\\n\",1],[\"                            ))\\n                        }\\n                        \\n                    } else if let peerId = subject.arguments?.fromPeerId, var peer = state.peerMap[peerId] {\\n                        if let toPeerId = subject.arguments?.auctionToPeerId, toPeerId != component.context.account.peerId, let selfPeer =  state.peerMap[component.context.account.peerId] {\\n                            peer = selfPeer\\n\",\"                            ))\\n                        }\\n                        \\n                        if !isAyuFakeNft {\\n                            let ayuLocale = strings.baseLanguageCode\\n                            for holderId in state.ayuFakeHolderIds {\\n                                guard let holderPeer = state.peerMap[holderId] else {\\n                                    continue\\n                                }\\n                                tableItems.append(.init(\\n                                    id: \\\"ayu_fake_holder_\\\\(holderId.toInt64())\\\",\\n                                    title: i18n(\\\"Ayu.FakeNft.ShownBy\\\", ayuLocale),\\n                                    component: AnyComponent(\\n                                        HStack([\\n                                            AnyComponentWithIdentity(\\n                                                id: AnyHashable(0),\\n                                                component: AnyComponent(Button(\\n                                                    content: AnyComponent(\\n                                                        PeerTableCellComponent(\\n                                                            context: component.context,\\n                                                            theme: theme,\\n                                                            strings: strings,\\n                                                            peer: holderPeer\\n                                                        )\\n                                                    ),\\n                                                    action: { [weak state] in\\n                                                        state?.openPeer(holderPeer, profile: true)\\n                                                    }\\n                                                ))\\n                                            ),\\n                                            AnyComponentWithIdentity(\\n                                                id: AnyHashable(1),\\n                                                component: AnyComponent(\\n                                                    MultilineTextComponent(text: .plain(NSAttributedString(string: \\\"⚠️ \\\" + i18n(\\\"Ayu.FakeNumber.Plaque\\\", ayuLocale), font: Font.semibold(13.0), textColor: theme.list.itemDestructiveColor)), maximumNumberOfLines: 1)\\n                                                )\\n                                            )\\n                                        ], spacing: 6.0)\\n                                    )\\n                                ))\\n                            }\\n                        }\\n                        \\n                    } else if let peerId = subject.arguments?.fromPeerId, var peer = state.peerMap[peerId] {\\n                        if let toPeerId = subject.arguments?.auctionToPeerId, toPeerId != component.context.account.peerId, let selfPeer =  state.peerMap[component.context.account.peerId] {\\n                            peer = selfPeer\\n\",1],[\"                                MultilineTextComponent(text: .plain(NSAttributedString(string: stringForMediumDate(timestamp: soldOut.lastSale, strings: strings, dateTimeFormat: dateTimeFormat), font: tableFont, textColor: tableTextColor)))\\n                            )\\n                        ))\\n                    } else if let date {\\n                        tableItems.append(.init(\\n                            id: \\\"date\\\",\\n                            title: strings.Gift_View_Date,\\n\",\"                                MultilineTextComponent(text: .plain(NSAttributedString(string: stringForMediumDate(timestamp: soldOut.lastSale, strings: strings, dateTimeFormat: dateTimeFormat), font: tableFont, textColor: tableTextColor)))\\n                            )\\n                        ))\\n                    } /*else*/; if let date { // MARK: Swiftgram\\n                        tableItems.append(.init(\\n                            id: \\\"date\\\",\\n                            title: strings.Gift_View_Date,\\n\",1],[\"            ))\\n            \\n            var rightControlItems: [GlassControlGroupComponent.Item] = []\\n            if uniqueGift != nil && !showWearPreview && !isDismantled {\\n                if let _ = component.subject.arguments?.canCraftDate {\\n                    rightControlItems.append(GlassControlGroupComponent.Item(\\n                        id: AnyHashable(\\\"craft\\\"),\\n\",\"            ))\\n            \\n            var rightControlItems: [GlassControlGroupComponent.Item] = []\\n            if uniqueGift != nil && !showWearPreview && !isDismantled && !isAyuFakeNft {\\n                if let _ = component.subject.arguments?.canCraftDate {\\n                    rightControlItems.append(GlassControlGroupComponent.Item(\\n                        id: AnyHashable(\\\"craft\\\"),\\n\",1],[\"    fileprivate let customAction: CustomAction?\\n\",\"    fileprivate let customAction: CustomAction?\\n    fileprivate let ayuFakeNft: Bool\\n\",1],[\"        togglePinnedToTop: ((StarGiftReference, Bool) -> Bool)? = nil,\\n        shareStory: ((StarGift.UniqueGift) -> Void)? = nil,\\n        openChatTheme: (() -> Void)? = nil,\\n        customAction: CustomAction? = nil\\n    ) {\\n        self.context = context\\n        self.subject = subject\\n        \\n        self.profileGiftsContext = profileGiftsContext\\n        self.updateSavedToProfile = updateSavedToProfile\\n\",\"        togglePinnedToTop: ((StarGiftReference, Bool) -> Bool)? = nil,\\n        shareStory: ((StarGift.UniqueGift) -> Void)? = nil,\\n        openChatTheme: (() -> Void)? = nil,\\n        customAction: CustomAction? = nil,\\n        ayuFakeNft: Bool = false\\n    ) {\\n        self.context = context\\n        self.subject = subject\\n        self.ayuFakeNft = ayuFakeNft\\n        \\n        self.profileGiftsContext = profileGiftsContext\\n        self.updateSavedToProfile = updateSavedToProfile\\n\",1]],\"submodules/TelegramUI/Components/PeerInfo/PeerInfoScreen/Sources/PeerInfoProfileItems.swift\":[[\"import Foundation\\nimport UIKit\\nimport Display\\n\",\"// MARK: Swiftgram\\nimport SGSimpleSettings\\nimport SGSettingsUI\\nimport SGStrings\\nimport CountrySelectionUI\\nimport Foundation\\nimport UIKit\\nimport Display\\n\",1],[\"import BoostLevelIconComponent\\n\",\"import BoostLevelIconComponent\\nimport AyuGramProfileExtras\\n\",1],[\"enum InfoSection: Int, CaseIterable {\\n    case unofficial\\n    case community\\n\",\"enum InfoSection: Int, CaseIterable {\\n    case unofficial\\n    case community\\n    case swiftgram\\n\",1],[\"}\\n\\nfunc infoItems(\\n    data: PeerInfoScreenData?,\\n    context: AccountContext,\\n    presentationData: PresentationData,\\n    interaction: PeerInfoInteraction,\\n\",\"}\\n\\nfunc infoItems(\\n    nearestChatParticipant: (String?, Int32?), showProfileId: Bool, data: PeerInfoScreenData?,\\n    context: AccountContext,\\n    presentationData: PresentationData,\\n    interaction: PeerInfoInteraction,\\n\",1],[\"    }\\n    \\n    var currentPeerInfoSection: InfoSection = .peerInfo\\n        \\n    var items: [InfoSection: [PeerInfoScreenItem]] = [:]\\n    for section in InfoSection.allCases {\\n\",\"    }\\n    \\n    var currentPeerInfoSection: InfoSection = .peerInfo\\n\\n    // MARK: Swiftgram\\n    var sgItemId = 0\\n    var idText = \\\"\\\"\\n    var isMutualContact = false\\n    //    var isUser = false\\n    //    let lang = presentationData.strings.baseLanguageCode\\n        \\n    var items: [InfoSection: [PeerInfoScreenItem]] = [:]\\n    for section in InfoSection.allCases {\\n\",1],[\"        let ItemAbout = 3003\\n        let ItemNote = 3004\\n        let ItemAppFooter = 3005\\n        let ItemAffiliate = 4000\\n        let ItemAffiliateInfo = 4001\\n        let ItemBusinessHours = 5000\\n\",\"        let ItemAbout = 3003\\n        let ItemNote = 3004\\n        let ItemAppFooter = 3005\\n        let ItemAyuFakeNumber = 3006\\n        let ItemAffiliate = 4000\\n        let ItemAffiliateInfo = 4001\\n        let ItemBusinessHours = 5000\\n\",1],[\"        if let cachedUserData = data.cachedData as? CachedUserData, cachedUserData.flags.contains(.unofficialSecurityRisk) {\\n            items[.unofficial]!.append(PeerInfoScreenInfoItem(id: 0, title: \\\"\\\", text: .plain(presentationData.strings.PeerInfo_UnofficialSecurityRisk(EnginePeer(user).compactDisplayTitle).string), style: .compact, linkAction: nil))\\n        }\\n        \\n        if !callMessages.isEmpty {\\n            items[.calls]!.append(PeerInfoScreenCallListItem(id: ItemCallList, messages: callMessages))\\n\",\"        if let cachedUserData = data.cachedData as? CachedUserData, cachedUserData.flags.contains(.unofficialSecurityRisk) {\\n            items[.unofficial]!.append(PeerInfoScreenInfoItem(id: 0, title: \\\"\\\", text: .plain(presentationData.strings.PeerInfo_UnofficialSecurityRisk(EnginePeer(user).compactDisplayTitle).string), style: .compact, linkAction: nil))\\n        }\\n        // MARK: Swiftgram\\n        isMutualContact = user.flags.contains(.mutualContact)\\n        idText = String(user.id.id._internalGetInt64Value())\\n//        isUser = true\\n        \\n        if !callMessages.isEmpty {\\n            items[.calls]!.append(PeerInfoScreenCallListItem(id: ItemCallList, messages: callMessages))\\n\",1],[\"            ))\\n        }\\n        \\n        if let phone = user.phone {\\n            let formattedPhone = formatPhoneNumber(context: context, number: phone)\\n            let label: String\\n            if formattedPhone.hasPrefix(\\\"+888 \\\") {\\n\",\"            ))\\n        }\\n        \\n        if let phone = user.phone, !(SGSimpleSettings.shared.hidePhoneInSettings && isMyProfile) {\\n            let formattedPhone = formatPhoneNumber(context: context, number: phone)\\n            let label: String\\n            if formattedPhone.hasPrefix(\\\"+888 \\\") {\\n\",1],[\"                interaction.requestLayout(animated)\\n            }))\\n        }\\n        if let mainUsername = user.addressName {\\n            var additionalUsernames: String?\\n            let usernames = user.usernames.filter { $0.isActive && $0.username != mainUsername }\\n            if !usernames.isEmpty {\\n                additionalUsernames = presentationData.strings.Profile_AdditionalUsernames(String(usernames.map { \\\"@\\\\($0.username)\\\" }.joined(separator: \\\", \\\"))).string\\n            }\\n            \\n            items[currentPeerInfoSection]!.append(\\n\",\"                interaction.requestLayout(animated)\\n            }))\\n        }\\n        if let ayuNumber = ayuGramProfileEntry(peerId: user.id)?.number, ayuNumber != user.phone.flatMap({ AyuGramProfileEntry.normalizeNumber($0) }) {\\n            items[currentPeerInfoSection]!.append(PeerInfoScreenLabeledValueItem(id: ItemAyuFakeNumber, label: i18n(\\\"Ayu.FakeNumber.Label\\\", presentationData.strings.baseLanguageCode), text: AyuGramProfileEntry.formatNumber(ayuNumber), textColor: .accent, action: { node, progress in\\n                interaction.openPhone(ayuNumber, node, nil, progress)\\n            }, longTapAction: nil, contextAction: { node, gesture, _ in\\n                interaction.openPhone(ayuNumber, node, gesture, nil)\\n            }, requestLayout: { animated in\\n                interaction.requestLayout(animated)\\n            }))\\n        }\\n        let ayuFakeUsernames: [String] = (ayuGramProfileEntry(peerId: user.id)?.usernames ?? []).filter { name in\\n            return !user.usernames.contains(where: { $0.username.lowercased() == name })\\n        }\\n        if let mainUsername = user.addressName {\\n            var additionalUsernames: String?\\n            let usernames = user.usernames.filter { $0.isActive && $0.username != mainUsername }\\n            let shownUsernames = usernames.map { \\\"@\\\\($0.username)\\\" } + ayuFakeUsernames.map { \\\"@\\\\($0)\\\" }\\n            if !shownUsernames.isEmpty {\\n                additionalUsernames = presentationData.strings.Profile_AdditionalUsernames(String(shownUsernames.joined(separator: \\\", \\\"))).string\\n            }\\n            \\n            items[currentPeerInfoSection]!.append(\\n\",1],[\"                    }\\n                )\\n            )\\n        }\\n        \\n        if let cachedData = data.cachedData as? CachedUserData {\\n\",\"                    }\\n                )\\n            )\\n        } else if let firstFakeUsername = ayuFakeUsernames.first {\\n            let otherFakeUsernames = ayuFakeUsernames.dropFirst().map { \\\"@\\\\($0)\\\" }\\n            items[currentPeerInfoSection]!.append(\\n                PeerInfoScreenLabeledValueItem(\\n                    id: ItemUsername,\\n                    label: presentationData.strings.Profile_Username,\\n                    text: \\\"@\\\\(firstFakeUsername)\\\",\\n                    additionalText: otherFakeUsernames.isEmpty ? nil : presentationData.strings.Profile_AdditionalUsernames(String(otherFakeUsernames.joined(separator: \\\", \\\"))).string,\\n                    textColor: .accent,\\n                    action: { _, progress in\\n                        interaction.openUsername(firstFakeUsername, true, progress)\\n                    }, linkItemAction: { type, item, _, _, progress in\\n                        if case .tap = type {\\n                            if case let .mention(username) = item {\\n                                interaction.openUsername(String(username[username.index(username.startIndex, offsetBy: 1)...]), false, progress)\\n                            }\\n                        }\\n                    }, requestLayout: { animated in\\n                        interaction.requestLayout(animated)\\n                    }\\n                )\\n            )\\n        }\\n        \\n        if let cachedData = data.cachedData as? CachedUserData {\\n\",1],[\"            }\\n        }\\n    } else if case let .channel(channel) = data.peer {\\n        let ItemUsername = 1\\n        let ItemUsernameInfo = 2\\n        let ItemAbout = 3\\n\",\"            }\\n        }\\n    } else if case let .channel(channel) = data.peer {\\n        // MARK: Swiftgram\\n        idText = \\\"-100\\\" + String(channel.id.id._internalGetInt64Value())\\n        let ItemSGRecentActions = 20\\n        \\n        let ItemUsername = 1\\n        let ItemUsernameInfo = 2\\n        let ItemAbout = 3\\n\",1],[\"\\n                if case .broadcast = channel.info {\\n                    var canEditMembers = false\\n                    if channel.hasPermission(.banMembers) {\\n                        canEditMembers = true\\n                    }\\n                    if canEditMembers {\\n\",\"\\n                if case .broadcast = channel.info {\\n                    var canEditMembers = false\\n                    if channel.adminRights != nil || channel.flags.contains(.isCreator) { // MARK: Swiftgram\\n                        canEditMembers = true\\n                    }\\n                    if canEditMembers {\\n\",1],[\"                    items[section]!.append(PeerInfoScreenDisclosureItem(id: ItemEdit, label: .none, text: settingsTitle, icon: PresentationResourcesSettings.settings, action: {\\n                        interaction.openEditing()\\n                    }))\\n                }\\n                \\n                if channel.hasPermission(.manageDirect), let personalChannel = data.personalChannel {\\n\",\"                    items[section]!.append(PeerInfoScreenDisclosureItem(id: ItemEdit, label: .none, text: settingsTitle, icon: PresentationResourcesSettings.settings, action: {\\n                        interaction.openEditing()\\n                    }))\\n     \\n                    // MARK: Swiftgram\\n                    if channel.hasPermission(.banMembers) || channel.flags.contains(.isCreator) {\\n                        items[section]!.append(PeerInfoScreenDisclosureItem(id: ItemSGRecentActions, label: .none, text: presentationData.strings.Group_Info_AdminLog, icon: PresentationResourcesSettings.recentActions, action: {\\n                            interaction.openRecentActions()\\n                        }))\\n                    }\\n                    //\\n                }\\n                \\n                if channel.hasPermission(.manageDirect), let personalChannel = data.personalChannel {\\n\",1],[\"            }\\n        }\\n    } else if case let .legacyGroup(group) = data.peer {\\n        if let cachedData = data.cachedData as? CachedGroupData {\\n            let aboutText: String?\\n            if group.isFake {\\n\",\"            }\\n        }\\n    } else if case let .legacyGroup(group) = data.peer {\\n        // MARK: Swiftgram\\n        idText = String(group.id.id._internalGetInt64Value())\\n         \\n        if let cachedData = data.cachedData as? CachedGroupData {\\n            let aboutText: String?\\n            if group.isFake {\\n\",1],[\"        }\\n    }\\n    \\n    var result: [(AnyHashable, [PeerInfoScreenItem])] = []\\n    for section in InfoSection.allCases {\\n        if let sectionItems = items[section], !sectionItems.isEmpty {\\n\",\"        }\\n    }\\n    \\n    // MARK: Swiftgram\\n    if showProfileId {\\n        items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: \\\"id: \\\\(idText)\\\", text: \\\"\\\", textColor: .primary, action: nil, longTapAction: { sourceNode in\\n            interaction.openPeerInfoContextMenu(.copy(idText), sourceNode, nil)\\n        }, requestLayout: { _ in\\n            interaction.requestLayout(false)\\n        }))\\n        sgItemId += 1\\n    }\\n    \\n    if SGSimpleSettings.shared.showDC {\\n        var dcId: Int? = nil\\n//        var dcLocation: String = \\\"\\\"\\n        var phoneCountryText = \\\"\\\"\\n        \\n        var dcLabel = \\\"\\\"\\n        var dcText: String = \\\"\\\"\\n        \\n        if let cachedData = data.cachedData as? CachedUserData, let phoneCountry = cachedData.peerStatusSettings?.phoneCountry {\\n            var countryName = \\\"\\\"\\n            let countriesConfiguration = context.currentCountriesConfiguration.with { $0 }\\n            if let country = countriesConfiguration.countries.first(where: { $0.id == phoneCountry }) {\\n                countryName = country.localizedName ?? country.name\\n            } else if phoneCountry == \\\"FT\\\" {\\n                countryName = presentationData.strings.Chat_NonContactUser_AnonymousNumber\\n            } else if phoneCountry == \\\"TS\\\" {\\n                countryName = \\\"Test\\\"\\n            }\\n            phoneCountryText = emojiFlagForISOCountryCode(phoneCountry) + \\\" \\\" + countryName\\n        }\\n        if let peer = data.peer, let smallProfileImage = peer.smallProfileImage, let cloudResource = smallProfileImage.resource as? CloudPeerPhotoSizeMediaResource {\\n            dcId = cloudResource.datacenterId\\n            \\n//            switch (dcId) {\\n//                case 1:\\n//                    dcLocation = \\\"Miami\\\"\\n//                case 2:\\n//                    dcLocation = \\\"Amsterdam\\\"\\n//                case 3:\\n//                    dcLocation = \\\"Miami\\\"\\n//                case 4:\\n//                    dcLocation = \\\"Amsterdam\\\"\\n//                case 5:\\n//                    dcLocation = \\\"Singapore\\\"\\n//                default:\\n//                    break\\n//            }\\n        }\\n        \\n        if let dcId = dcId {\\n            dcLabel = \\\"dc: \\\\(dcId)\\\"\\n            if phoneCountryText.isEmpty {\\n//                if !dcLocation.isEmpty {\\n//                    dcLabel += \\\" \\\\(dcLocation)\\\"\\n//                }\\n            } else {\\n                dcText = \\\"\\\\(phoneCountryText)\\\"\\n            }\\n        } else if !phoneCountryText.isEmpty {\\n            dcLabel = \\\"dc: ?\\\"\\n            dcText = phoneCountryText\\n        }\\n\\n        if !dcText.isEmpty || !dcLabel.isEmpty {\\n            items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: dcLabel, text: dcText, textColor: .primary, action: nil, longTapAction: { sourceNode in\\n                interaction.openPeerInfoContextMenu(.aboutDC, sourceNode, nil)\\n            }, requestLayout: { _ in\\n                interaction.requestLayout(false)\\n            }))\\n            sgItemId += 1\\n        }\\n    }\\n    \\n    if SGSimpleSettings.shared.showCreationDate {\\n        if let channelCreationTimestamp = data.channelCreationTimestamp {\\n            let creationDateString = stringForDate(timestamp: channelCreationTimestamp, strings: presentationData.strings)\\n            items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: i18n(\\\"Chat.Created\\\", presentationData.strings.baseLanguageCode, creationDateString), text: \\\"\\\", action: nil, longTapAction: { sourceNode in\\n                interaction.openPeerInfoContextMenu(.copy(creationDateString), sourceNode, nil)\\n            }, requestLayout: { _ in\\n                interaction.requestLayout(false)\\n            }))\\n            sgItemId += 1\\n        }\\n    }\\n    \\n    if let invitedAt = nearestChatParticipant.1 {\\n        let joinedDateString = stringForDate(timestamp: invitedAt, strings: presentationData.strings)\\n        items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: i18n(\\\"Chat.JoinedDateTitle\\\", presentationData.strings.baseLanguageCode, nearestChatParticipant.0 ?? \\\"chat\\\") , text: joinedDateString, action: nil, longTapAction: { sourceNode in\\n            interaction.openPeerInfoContextMenu(.copy(joinedDateString), sourceNode, nil)\\n        }, requestLayout: { _ in\\n            interaction.requestLayout(false)\\n        }))\\n        sgItemId += 1\\n    }\\n    \\n    if SGSimpleSettings.shared.showRegDate {\\n        var regDateString = \\\"\\\"\\n        if let cachedData = data.cachedData as? CachedUserData, let registrationDate = cachedData.peerStatusSettings?.registrationDate {\\n            let components = registrationDate.components(separatedBy: \\\".\\\")\\n            if components.count == 2, let first = Int32(components[0]), let second = Int32(components[1]) {\\n                let month = first - 1\\n                let year = second - 1900\\n                regDateString = stringForMonth(strings: presentationData.strings, month: month, ofYear: year)\\n            }\\n        }\\n        if let regDate = data.regDate, regDateString.isEmpty {\\n            let regTimestamp = Int32((regDate.from + regDate.to) / 2)\\n            switch (context.currentAppConfiguration.with { $0 }.sgWebSettings.global.regdateFormat) {\\n                case \\\"year\\\":\\n                    regDateString = stringForDateWithoutDayAndMonth(date: Date(timeIntervalSince1970: Double(regTimestamp)), strings: presentationData.strings)\\n                case \\\"month\\\":\\n                    regDateString = stringForDateWithoutDay(date: Date(timeIntervalSince1970: Double(regTimestamp)), strings: presentationData.strings)\\n                default:\\n                    regDateString = stringForDate(timestamp: regTimestamp, strings: presentationData.strings)\\n            }\\n        }\\n        if !regDateString.isEmpty {\\n            items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: i18n(\\\"Chat.RegDate\\\", presentationData.strings.baseLanguageCode), text: regDateString, action: nil, longTapAction: { sourceNode in\\n                interaction.openPeerInfoContextMenu(.copy(regDateString), sourceNode, nil)\\n            }, requestLayout: { _ in\\n                interaction.requestLayout(false)\\n            }))\\n            sgItemId += 1\\n        }\\n    }\\n    if isMutualContact {\\n        items[.swiftgram]!.append(PeerInfoScreenLabeledValueItem(id: sgItemId, label: i18n(\\\"MutualContact.Label\\\", presentationData.strings.baseLanguageCode), text: \\\"\\\", action: nil, longTapAction: { _ in }, requestLayout: { _ in\\n            interaction.requestLayout(false)\\n        }))\\n        sgItemId += 1\\n    }\\n    \\n    \\n    var result: [(AnyHashable, [PeerInfoScreenItem])] = []\\n    for section in InfoSection.allCases {\\n        if let sectionItems = items[section], !sectionItems.isEmpty {\\n\",1],[\"                }\\n                \\n                var canEditMembers = false\\n                if channel.hasPermission(.banMembers) && (channel.adminRights != nil || channel.flags.contains(.isCreator)) {\\n                    canEditMembers = true\\n                }\\n                if canEditMembers {\\n\",\"                }\\n                \\n                var canEditMembers = false\\n                if /*channel.hasPermission(.banMembers) &&*/ (channel.adminRights != nil || channel.flags.contains(.isCreator)) { // MARK: Swiftgram\\n                    canEditMembers = true\\n                }\\n                if canEditMembers {\\n\",1]],\"submodules/TelegramUI/Sources/AppDelegate.swift\":[[\"import UIKit\\nimport SwiftSignalKit\\nimport Display\\n\",\"// MARK: Swiftgram\\nimport ChatListUI\\nimport BrowserUI\\nimport StoreKit\\nimport SGIAP\\nimport SGAPI\\nimport SGDeviceToken\\nimport SGAPIToken\\n\\nimport SGActionRequestHandlerSanitizer\\nimport SGGHSettings\\nimport SGAPIWebSettings\\nimport SGLogging\\nimport SGAppGroupIdentifier\\nimport SGStrings\\nimport SGSimpleSettings\\nimport SGSettingsUI\\nimport UIKit\\nimport SwiftSignalKit\\nimport Display\\n\",1],[\"import MetalEngine\\nimport RecaptchaEnterprise\\nimport NavigationBarNode\\nimport NavigationBarComponent\\nimport NavigationExpansionTransition\\nimport ContextUI\\n\",\"import MetalEngine\\nimport RecaptchaEnterprise\\nimport NavigationBarNode\\nimport LegacyNavigationBarNode\\nimport NavigationBarComponent\\nimport NavigationExpansionTransition\\nimport ContextUI\\n\",1],[\"        }\\n        \\n        let baseAppBundleId = Bundle.main.bundleIdentifier!\\n        let appGroupName = \\\"group.\\\\(baseAppBundleId)\\\"\\n\\n        let configuration = URLSessionConfiguration.background(withIdentifier: identifier)\\n        configuration.sharedContainerIdentifier = appGroupName\\n        configuration.isDiscretionary = false\\n        let session = URLSession(configuration: configuration, delegate: self, delegateQueue: .main)\\n        self.urlSessions.append(session)\\n\",\"        }\\n        \\n        let baseAppBundleId = Bundle.main.bundleIdentifier!\\n        let appGroupName = sgResolvedAppGroupIdentifier(base: baseAppBundleId)\\n\\n        let configuration = URLSessionConfiguration.background(withIdentifier: identifier)\\n        // Without the app group entitlement (sideloaded installs) the shared container does not exist.\\n        if FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName) != nil {\\n            configuration.sharedContainerIdentifier = appGroupName\\n        }\\n        configuration.isDiscretionary = false\\n        let session = URLSession(configuration: configuration, delegate: self, delegateQueue: .main)\\n        self.urlSessions.append(session)\\n\",1],[\"    private let regularDeviceToken = Promise<Data?>(nil)\\n    \\n    private var recaptchaClientsBySiteKey: [String: Promise<RecaptchaClient>] = [:]\\n        \\n    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {\\n        precondition(!testIsLaunched)\\n        testIsLaunched = true\\n        CrashReportCollector.shared.start()\\n\",\"    private let regularDeviceToken = Promise<Data?>(nil)\\n    \\n    private var recaptchaClientsBySiteKey: [String: Promise<RecaptchaClient>] = [:]\\n    \\n    private var ayuLegacyLaunchMarked = false\\n    private var ayuLegacyCrashGuardToastShown = false\\n        \\n    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {\\n        AyuLegacyUILaunch.prime(countsAsUserLaunch: application.applicationState != .background)\\n        AyuGramFrameRateCap.install()\\n        precondition(!testIsLaunched)\\n        testIsLaunched = true\\n        CrashReportCollector.shared.start()\\n\",1],[\"        defaultNavigationExpansionRenderer = { source, destination, operation in\\n            return NavigationExpansionRendererImpl.make(source: source, destination: destination, operation: operation)\\n        }\\n        makeContextControllerImpl = { context, presentationData, configuration, recognizer, gesture, workaroundUseLegacyImplementation, disableScreenshots, hideReactionPanelTail in\\n            return ContextControllerImpl(\\n                context: context,\\n\",\"        defaultNavigationExpansionRenderer = { source, destination, operation in\\n            return NavigationExpansionRendererImpl.make(source: source, destination: destination, operation: operation)\\n        }\\n        if AyuLegacyUI.isEnabled {\\n            defaultNavigationBarImpl = { presentationData in\\n                return LegacyNavigationBarNode(presentationData: presentationData)\\n            }\\n            defaultNavigationBarTransitionRenderer = nil\\n            defaultNavigationExpansionRenderer = nil\\n        }\\n        makeContextControllerImpl = { context, presentationData, configuration, recognizer, gesture, workaroundUseLegacyImplementation, disableScreenshots, hideReactionPanelTail in\\n            return ContextControllerImpl(\\n                context: context,\\n\",1],[\"        }\\n        self.window = window\\n        self.nativeWindow = window\\n        \\n        hostView.containerView.layer.addSublayer(MetalEngine.shared.rootLayer)\\n        // On the first start after an update, compile the pipelines that would otherwise stall their first use.\\n        if MetalEngine.shared.pipelineCache.isFresh {\\n\",\"        }\\n        self.window = window\\n        self.nativeWindow = window\\n        // MARK: Swiftgram\\n        if sgHardReset(present: self.mainWindow?.presentNative, beforePresent: { self.window?.makeKeyAndVisible() }) {\\n            return true\\n        }\\n        //\\n        \\n        AyuGramRenderGate.install()\\n        hostView.containerView.layer.addSublayer(MetalEngine.shared.rootLayer)\\n        // On the first start after an update, compile the pipelines that would otherwise stall their first use.\\n        if MetalEngine.shared.pipelineCache.isFresh {\\n\",1],[\"        let appVersion = (Bundle.main.infoDictionary?[\\\"CFBundleShortVersionString\\\"] as? String) ?? \\\"unknown\\\"\\n        \\n        let baseAppBundleId = Bundle.main.bundleIdentifier!\\n        let appGroupName = \\\"group.\\\\(baseAppBundleId)\\\"\\n        try! PasscodeEnvironment.shared.configure(PasscodeConfiguration(appGroupIdentifier: appGroupName, processRole: .mainApp, biometricKeychainService: walletBiometricKeychainService), privateAccessGroup: {\\n            BuildConfig.keychainAccessGroup(baseAppBundleId: baseAppBundleId)\\n        })\\n        let maybeAppGroupUrl = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName)\\n        \\n        let buildConfig = BuildConfig(baseAppBundleId: baseAppBundleId)\\n        self.buildConfig = buildConfig\\n\",\"        let appVersion = (Bundle.main.infoDictionary?[\\\"CFBundleShortVersionString\\\"] as? String) ?? \\\"unknown\\\"\\n        \\n        let baseAppBundleId = Bundle.main.bundleIdentifier!\\n        let appGroupName = sgResolvedAppGroupIdentifier(base: baseAppBundleId)\\n        try! PasscodeEnvironment.shared.configure(PasscodeConfiguration(appGroupIdentifier: appGroupName, processRole: .mainApp, biometricKeychainService: walletBiometricKeychainService), privateAccessGroup: {\\n            BuildConfig.keychainAccessGroup(baseAppBundleId: baseAppBundleId)\\n        })\\n        let maybeAppGroupUrl = sgAppGroupContainerURL(appGroupName)\\n        \\n        let buildConfig = BuildConfig(baseAppBundleId: baseAppBundleId)\\n        self.buildConfig = buildConfig\\n\",1],[\"            rootPath = rootPathForBasePath(appGroupUrl.path)\\n        }\\n        if !isUITest {\\n            performAppGroupUpgrades(appGroupPath: appGroupUrl.path, rootPath: rootPath)\\n        }\\n        \\n        let deviceSpecificEncryptionParameters = BuildConfig.deviceSpecificEncryptionParameters(rootPath, baseAppBundleId: baseAppBundleId)\\n\",\"            rootPath = rootPathForBasePath(appGroupUrl.path)\\n        }\\n        if !isUITest {\\n        performAppGroupUpgrades(appGroupPath: appGroupUrl.path, rootPath: rootPath)\\n        AyuGramSessionLog.log(\\\"launch bundle=\\\\(baseAppBundleId) storage=\\\\(FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupName) != nil ? \\\"group\\\" : \\\"fallback\\\") metadata=\\\\(FileManager.default.fileExists(atPath: rootPath + \\\"/accounts-metadata\\\")) key=\\\\(FileManager.default.fileExists(atPath: rootPath + \\\"/.tempkey\\\"))\\\")\\n        }\\n        \\n        let deviceSpecificEncryptionParameters = BuildConfig.deviceSpecificEncryptionParameters(rootPath, baseAppBundleId: baseAppBundleId)\\n\",1],[\"                icons.append(PresentationAppIcon(name: \\\"PremiumTurbo\\\", imageName: \\\"PremiumTurbo\\\", isPremium: true))\\n                icons.append(PresentationAppIcon(name: \\\"PremiumBlack\\\", imageName: \\\"PremiumBlack\\\", isPremium: true))\\n                \\n                return icons\\n            } else {\\n                return []\\n            }\\n        }, getAlternateIconName: {\\n            if #available(iOS 10.3, *) {\\n                return application.alternateIconName\\n            } else {\\n                return nil\\n            }\\n        }, requestSetAlternateIconName: { name, completion in\\n            application.setAlternateIconName(name, completionHandler: { error in\\n                if let error = error {\\n                   Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"failed to set alternate icon with error \\\\(error.localizedDescription)\\\")\\n                }\\n                completion(error == nil)\\n            })\\n        }, forceOrientation: { orientation in\\n            let value = orientation.rawValue\\n\",\"                icons.append(PresentationAppIcon(name: \\\"PremiumTurbo\\\", imageName: \\\"PremiumTurbo\\\", isPremium: true))\\n                icons.append(PresentationAppIcon(name: \\\"PremiumBlack\\\", imageName: \\\"PremiumBlack\\\", isPremium: true))\\n                \\n                \\n                // MARK: Swiftgram\\n                icons = [\\n                    PresentationAppIcon(name: \\\"AyuClassic\\\", imageName: \\\"AyuClassic\\\", isDefault: true),\\n                    PresentationAppIcon(name: \\\"AyuPurple\\\", imageName: \\\"AyuPurple\\\"),\\n                    PresentationAppIcon(name: \\\"AyuRed\\\", imageName: \\\"AyuRed\\\"),\\n                    // Official Telegram icons\\n                    PresentationAppIcon(name: \\\"BlueIcon\\\", imageName: \\\"BlueIcon\\\"),\\n                    PresentationAppIcon(name: \\\"New2\\\", imageName: \\\"New2\\\"),\\n                    PresentationAppIcon(name: \\\"New1\\\", imageName: \\\"New1\\\"),\\n                    PresentationAppIcon(name: \\\"BlackIcon\\\", imageName: \\\"BlackIcon\\\"),\\n                    PresentationAppIcon(name: \\\"BlueClassicIcon\\\", imageName: \\\"BlueClassicIcon\\\"),\\n                    PresentationAppIcon(name: \\\"BlackClassicIcon\\\", imageName: \\\"BlackClassicIcon\\\"),\\n                    PresentationAppIcon(name: \\\"BlueFilledIcon\\\", imageName: \\\"BlueFilledIcon\\\"),\\n                    PresentationAppIcon(name: \\\"BlackFilledIcon\\\", imageName: \\\"BlackFilledIcon\\\"),\\n                    PresentationAppIcon(name: \\\"WhiteFilledIcon\\\", imageName: \\\"WhiteFilledIcon\\\"),\\n                    PresentationAppIcon(name: \\\"Premium\\\", imageName: \\\"Premium\\\"),\\n                    PresentationAppIcon(name: \\\"PremiumTurbo\\\", imageName: \\\"PremiumTurbo\\\"),\\n                    PresentationAppIcon(name: \\\"PremiumBlack\\\", imageName: \\\"PremiumBlack\\\"),\\n                    PresentationAppIcon(name: \\\"SGDefault\\\", imageName: \\\"SGDefault\\\"),\\n                    PresentationAppIcon(name: \\\"SGBlack\\\", imageName: \\\"SGBlack\\\"),\\n                    PresentationAppIcon(name: \\\"SGLegacy\\\", imageName: \\\"SGLegacy\\\"),\\n                    PresentationAppIcon(name: \\\"SGInverted\\\", imageName: \\\"SGInverted\\\"),\\n                    PresentationAppIcon(name: \\\"SGWhite\\\", imageName: \\\"SGWhite\\\"),\\n                    PresentationAppIcon(name: \\\"SGNight\\\", imageName: \\\"SGNight\\\"),\\n                    PresentationAppIcon(name: \\\"SGSky\\\", imageName: \\\"SGSky\\\"),\\n                    PresentationAppIcon(name: \\\"SGTitanium\\\", imageName: \\\"SGTitanium\\\"),\\n                    PresentationAppIcon(name: \\\"SGPro\\\", imageName: \\\"SGPro\\\"),\\n                    PresentationAppIcon(name: \\\"SGDay\\\", imageName: \\\"SGDay\\\"),\\n                    PresentationAppIcon(name: \\\"SGGold\\\", imageName: \\\"SGGold\\\"),\\n                    PresentationAppIcon(name: \\\"SGDucky\\\", imageName: \\\"SGDucky\\\"),\\n                    PresentationAppIcon(name: \\\"SGNeon\\\", imageName: \\\"SGNeon\\\"),\\n                    PresentationAppIcon(name: \\\"SGNeonBlue\\\", imageName: \\\"SGNeonBlue\\\"),\\n                    PresentationAppIcon(name: \\\"SGGlass\\\", imageName: \\\"SGGlass\\\"),\\n                    PresentationAppIcon(name: \\\"SGSparkling\\\", imageName: \\\"SGSparkling\\\"),\\n                    PresentationAppIcon(name: \\\"SGBeta\\\", imageName: \\\"SGBeta\\\"),\\n                ]\\n                // AyuGram: every bundled icon is available without Telegram Premium or Swiftgram Pro.\\n                \\n                return icons\\n            } else {\\n                return []\\n            }\\n        }, getAlternateIconName: {\\n            if #available(iOS 10.3, *) {\\n                return AyuGramIconSettings.selectedName ?? application.alternateIconName\\n            } else {\\n                return nil\\n            }\\n        }, requestSetAlternateIconName: { name, completion in\\n            AyuGramIconSettings.select(name)\\n            NotificationCenter.default.post(name: Notification.Name(\\\"AyuGram.AppIcon.didChange\\\"), object: nil)\\n            guard application.supportsAlternateIcons else { completion(false); return }\\n            application.setAlternateIconName(name, completionHandler: { error in\\n                if let error = error {\\n                   Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"failed to set alternate icon with error \\\\(error.localizedDescription)\\\")\\n                }\\n                DispatchQueue.main.async {\\n                    completion(error == nil)\\n                }\\n            })\\n        }, forceOrientation: { orientation in\\n            let value = orientation.rawValue\\n\",1],[\"            |> deliverOnMainQueue\\n            |> map { accountAndSettings -> AuthorizedApplicationContext? in\\n                return accountAndSettings.flatMap { context, callListSettings in\\n                    return AuthorizedApplicationContext(sharedApplicationContext: sharedApplicationContext, mainWindow: self.mainWindow, context: context as! AccountContextImpl, accountManager: sharedApplicationContext.sharedContext.accountManager, showCallsTab: callListSettings.showTab, reinitializedNotificationSettings: {\\n                        let _ = (self.context.get()\\n                        |> take(1)\\n                        |> deliverOnMainQueue).start(next: { context in\\n\",\"            |> deliverOnMainQueue\\n            |> map { accountAndSettings -> AuthorizedApplicationContext? in\\n                return accountAndSettings.flatMap { context, callListSettings in\\n                    return AuthorizedApplicationContext(sharedApplicationContext: sharedApplicationContext, mainWindow: self.mainWindow, context: context as! AccountContextImpl, accountManager: sharedApplicationContext.sharedContext.accountManager, showContactsTab: callListSettings.showContactsTab, showCallsTab: callListSettings.showTab, reinitializedNotificationSettings: {\\n                        let _ = (self.context.get()\\n                        |> take(1)\\n                        |> deliverOnMainQueue).start(next: { context in\\n\",1],[\"            var network: Network?\\n            if let context = context {\\n                network = context.context.account.network\\n            }\\n            \\n            Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"received context \\\\(String(describing: context)) account \\\\(String(describing: context?.context.account.id)) network \\\\(String(describing: network))\\\")\\n\",\"            var network: Network?\\n            if let context = context {\\n                network = context.context.account.network\\n                // MARK: Swiftgram\\n                sgDBResetIfNeeded(databasePath: context.context.sharedContext.accountManager.basePath + \\\"/db\\\", present: self.mainWindow?.presentNative)\\n            }\\n            \\n            Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"received context \\\\(String(describing: context)) account \\\\(String(describing: context?.context.account.id)) network \\\\(String(describing: network))\\\")\\n\",1],[\"                        print(\\\"Application: context took \\\\(readyTime) to become ready\\\")\\n                    }\\n                    print(\\\"Launch to ready took \\\\((CFAbsoluteTimeGetCurrent() - launchStartTime) * 1000.0) ms\\\")\\n\\n                    self.mainWindow.debugAction = nil\\n                    self.mainWindow.viewController = context.rootController\\n                    \\n                    #if DEBUG\\n                    if firstTime {\\n\",\"                        print(\\\"Application: context took \\\\(readyTime) to become ready\\\")\\n                    }\\n                    print(\\\"Launch to ready took \\\\((CFAbsoluteTimeGetCurrent() - launchStartTime) * 1000.0) ms\\\")\\n                    // AyuGram: offer a newer build once the interface is up.\\n                    ayuGramPresentUpdateIfNeeded(context: context.context)\\n                    ayuGramOpenWebSearch = { context, query in\\n                        guard let navigationController = context.sharedContext.mainWindow?.viewController as? NavigationController else {\\n                            return\\n                        }\\n                        guard let url = AyuGramSearchEngine.current.url(query: query) else {\\n                            return\\n                        }\\n                        navigationController.view.endEditing(true)\\n                        navigationController.pushViewController(BrowserScreen(context: context, subject: .webPage(url: url)))\\n                    }\\n                    ayuGramOpenAssistant = { context in\\n                        guard let navigationController = context.sharedContext.mainWindow?.viewController as? NavigationController else {\\n                            return\\n                        }\\n                        navigationController.pushViewController(ayuGramAssistantController(context: context))\\n                    }\\n                    ayuGramArmTamperWatchdog()\\n\\n                    self.mainWindow.debugAction = nil\\n                    self.mainWindow.viewController = context.rootController\\n                    ayuGramFloatingMove(to: context.rootController)\\n                    \\n                    #if DEBUG\\n                    if firstTime {\\n\",1],[\"                    self.registerForNotifications(context: context.context, authorize: authorizeNotifications)\\n                    \\n                    self.resetIntentsIfNeeded(context: context.context)\\n                    self.crashReportPromptDisposable.set(setupCrashReportPrompt(context: context.context, isInternalBuild: buildConfig.isInternalBuild, navigationController: context.rootController, present: { [weak appDelegate = self, weak applicationContext = context] controller in\\n                        guard let appDelegate, let applicationContext, appDelegate.contextValue === applicationContext else { return }\\n                        appDelegate.mainWindow.present(controller, on: .root)\\n\",\"                    self.registerForNotifications(context: context.context, authorize: authorizeNotifications)\\n                    \\n                    self.resetIntentsIfNeeded(context: context.context)\\n                    \\n                    // MARK: Swiftgram\\n                    updateSGWebSettingsInteractivelly(context: context.context)\\n                    updateSGGHSettingsInteractivelly(context: context.context)\\n                    let _ = (context.context.sharedContext.presentationData.start(next: { presentationData in\\n                        SGLocalizationManager.shared.downloadLocale(presentationData.strings.baseLanguageCode)\\n                    }))\\n                    if #available(iOS 13.0, *) {\\n                        let _ = Task {\\n                            let primaryContext = await self.getPrimaryContext(anyContext: context.context)\\n                            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Verifying Status \\\\(primaryContext.sharedContext.immediateSGStatus.status) for: \\\\(primaryContext.account.peerId.id._internalGetInt64Value())\\\")\\n                            let _ = await self.fetchSGStatus(primaryContext: primaryContext)\\n                        }\\n                    }\\n                    \\n                    self.crashReportPromptDisposable.set(setupCrashReportPrompt(context: context.context, isInternalBuild: buildConfig.isInternalBuild, navigationController: context.rootController, present: { [weak appDelegate = self, weak applicationContext = context] controller in\\n                        guard let appDelegate, let applicationContext, appDelegate.contextValue === applicationContext else { return }\\n                        appDelegate.mainWindow.present(controller, on: .root)\\n\",1],[\"                authContextReadyDisposable.set(nil)\\n            }\\n        }))\\n\\n\\n        let logoutDataSignal: Signal<(AccountManager, Set<PeerId>), NoError> = self.sharedContextPromise.get()\\n\",\"                authContextReadyDisposable.set(nil)\\n            }\\n        }))\\n        \\n        \\n        // MARK: Swiftgram\\n        if #available(iOS 13.0, *) {\\n            self.setupIAP()\\n        }\\n\\n\\n        let logoutDataSignal: Signal<(AccountManager, Set<PeerId>), NoError> = self.sharedContextPromise.get()\\n\",1],[\"        \\n        if let url = launchOptions?[.url] {\\n            if let url = url as? URL, url.scheme == \\\"tg\\\" || url.scheme == \\\"ton\\\" || url.scheme == buildConfig.appSpecificUrlScheme || WalletContext.isTonConnectUrl(url.absoluteString) {\\n                self.openUrlWhenReady(url: url, external: true)\\n            } else if let urlString = url as? String, urlString.lowercased().hasPrefix(\\\"tg:\\\") || urlString.lowercased().hasPrefix(\\\"ton:\\\") || urlString.lowercased().hasPrefix(\\\"\\\\(buildConfig.appSpecificUrlScheme):\\\") || WalletContext.isTonConnectUrl(urlString), let url = URL(string: urlString) {\\n                self.openUrlWhenReady(url: url, external: true)\\n            }\\n\",\"        \\n        if let url = launchOptions?[.url] {\\n            if let url = url as? URL, url.scheme == \\\"tg\\\" || url.scheme == \\\"ton\\\" || url.scheme == buildConfig.appSpecificUrlScheme || WalletContext.isTonConnectUrl(url.absoluteString) {\\n                self.openUrlWhenReady(url: sgActionRequestHandlerSanitizer(url), external: true)\\n            } else if let urlString = url as? String, urlString.lowercased().hasPrefix(\\\"tg:\\\") || urlString.lowercased().hasPrefix(\\\"ton:\\\") || urlString.lowercased().hasPrefix(\\\"\\\\(buildConfig.appSpecificUrlScheme):\\\") || WalletContext.isTonConnectUrl(urlString), let url = URL(string: urlString) {\\n                self.openUrlWhenReady(url: url, external: true)\\n            }\\n\",1],[\"    }\\n\\n    func attach(scene: UIWindowScene, connectionOptions: UIScene.ConnectionOptions) {\\n        self.statusBarHost?.scene = scene\\n        self.window?.windowScene = scene\\n\\n\",\"    }\\n\\n    func attach(scene: UIWindowScene, connectionOptions: UIScene.ConnectionOptions) {\\n        AyuLegacyUILaunch.countUserLaunch()\\n        self.statusBarHost?.scene = scene\\n        self.window?.windowScene = scene\\n\\n\",1],[\"    }\\n    \\n    func runForegroundTasks() {\\n        let _ = (self.sharedContextPromise.get()\\n        |> take(1)\\n        |> deliverOnMainQueue).start(next: { sharedApplicationContext in\\n\",\"    }\\n    \\n    func runForegroundTasks() {\\n        \\n        \\n        var sgTasksLaunched: Bool = false\\n        \\n        let _ = (self.sharedContextPromise.get()\\n        |> take(1)\\n        |> deliverOnMainQueue).start(next: { sharedApplicationContext in\\n\",1],[\"             |> take(1)\\n             |> deliverOnMainQueue).start(next: { activeAccounts in\\n                for (_, context, _) in activeAccounts.accounts {\\n                    (context.downloadedMediaStoreManager as? DownloadedMediaStoreManagerImpl)?.runTasks()\\n                }\\n            })\\n\",\"             |> take(1)\\n             |> deliverOnMainQueue).start(next: { activeAccounts in\\n                for (_, context, _) in activeAccounts.accounts {\\n                    // MARK: Swiftgram\\n                    if !sgTasksLaunched {\\n                        updateSGWebSettingsInteractivelly(context: context)\\n                        updateSGGHSettingsInteractivelly(context: context)\\n                        sgTasksLaunched = true\\n                    }\\n                    (context.downloadedMediaStoreManager as? DownloadedMediaStoreManagerImpl)?.runTasks()\\n                }\\n            })\\n\",1],[\"        \\n        SharedDisplayLinkDriver.shared.updateForegroundState(self.isActiveValue)\\n        \\n        func cancelWindowPanGestures(view: UIView) {\\n            if let gestureRecognizers = view.gestureRecognizers {\\n                for recognizer in gestureRecognizers {\\n\",\"        \\n        SharedDisplayLinkDriver.shared.updateForegroundState(self.isActiveValue)\\n        \\n        if AyuLegacyUI.isEnabled && !self.ayuLegacyLaunchMarked {\\n            self.ayuLegacyLaunchMarked = true\\n            DispatchQueue.main.asyncAfter(deadline: .now() + 5.0) {\\n                AyuLegacyUILaunch.markLaunchSucceeded()\\n            }\\n        }\\n        \\n        if AyuLegacyUILaunch.wasDisabledByCrashGuard && !self.ayuLegacyCrashGuardToastShown {\\n            self.ayuLegacyCrashGuardToastShown = true\\n            let _ = (self.authorizedContext()\\n            |> take(1)\\n            |> deliverOnMainQueue).start(next: { context in\\n                Queue.mainQueue().after(1.0, {\\n                    let presentationData = context.context.sharedContext.currentPresentationData.with { $0 }\\n                    let text = \\\"Ayu.LegacyUICrashGuard\\\".i18n(presentationData.strings.baseLanguageCode)\\n                    context.context.sharedContext.presentGlobalController(UndoOverlayController(presentationData: presentationData, content: .info(title: nil, text: text, timeout: nil, customUndoText: nil), action: { _ in return false }), nil)\\n                })\\n            })\\n        }\\n        \\n        func cancelWindowPanGestures(view: UIView) {\\n            if let gestureRecognizers = view.gestureRecognizers {\\n                for recognizer in gestureRecognizers {\\n\",1],[\"    \\n    func applicationWillTerminate(_ application: UIApplication) {\\n        Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"terminating\\\")\\n    }\\n    \\n    func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {\\n\",\"    \\n    func applicationWillTerminate(_ application: UIApplication) {\\n        Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"terminating\\\")\\n        AyuGramBackgroundNotifier.current?.notifyTerminated()\\n    }\\n    \\n    func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {\\n\",1],[\"            }\\n        }\\n        |> deliverOnMainQueue).start(next: { sharedContext, context, authContext in\\n            if let authContext = authContext, let confirmationCode = parseConfirmationCodeUrl(sharedContext: sharedContext, url: url) {\\n                authContext.rootController.applyConfirmationCode(confirmationCode)\\n            } else if let context = context {\\n\",\"            }\\n        }\\n        |> deliverOnMainQueue).start(next: { sharedContext, context, authContext in\\n            // AyuGram: Bark notifications open the app with this scheme; ayugram://chat?user=ID\\n            // (or chat=ID, channel=ID) also opens that chat.\\n            if url.scheme?.lowercased() == \\\"ayugram\\\" {\\n                if url.host != \\\"chat\\\", let context {\\n                    if ayuGramHandleDeepLink(context: context.context, url: url, navigationController: context.rootController) {\\n                        return\\n                    }\\n                }\\n                if url.host == \\\"chat\\\", let context, let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems {\\n                    var peerId: PeerId?\\n                    var messageNumber: Int32?\\n                    var accountTag: String?\\n                    for item in items {\\n                        if item.name == \\\"msg\\\", let value = item.value.flatMap({ Int32($0) }), value > 0 {\\n                            messageNumber = value\\n                            continue\\n                        }\\n                        if item.name == \\\"acct\\\", let value = item.value, !value.isEmpty {\\n                            accountTag = value\\n                            continue\\n                        }\\n                        guard let value = item.value.flatMap({ Int64($0) }) else {\\n                            continue\\n                        }\\n                        switch item.name {\\n                        case \\\"user\\\":\\n                            peerId = PeerId(namespace: Namespaces.Peer.CloudUser, id: PeerId.Id._internalFromInt64Value(value))\\n                        case \\\"chat\\\":\\n                            peerId = PeerId(namespace: Namespaces.Peer.CloudGroup, id: PeerId.Id._internalFromInt64Value(value))\\n                        case \\\"channel\\\":\\n                            peerId = PeerId(namespace: Namespaces.Peer.CloudChannel, id: PeerId.Id._internalFromInt64Value(value))\\n                        default:\\n                            break\\n                        }\\n                    }\\n                    if let peerId {\\n                        let messageId = messageNumber.flatMap { MessageId(peerId: peerId, namespace: Namespaces.Message.Cloud, id: $0) }\\n                        let sharedContext = context.context.sharedContext\\n                        let currentAccountId = context.context.account.id\\n                        let _ = (sharedContext.activeAccountContexts\\n                        |> take(1)\\n                        |> deliverOnMainQueue).start(next: { _, accounts, _ in\\n                            var accountId = currentAccountId\\n                            if let accountTag, let match = accounts.first(where: { ayuGramPushAccountTag($0.1.account.peerId) == accountTag }) {\\n                                accountId = match.0\\n                            }\\n                            sharedContext.navigateToChat(accountId: accountId, peerId: peerId, messageId: messageId)\\n                        })\\n                    }\\n                }\\n                return\\n            }\\n            let url = sgActionRequestHandlerSanitizer(url)\\n            if let authContext = authContext, let confirmationCode = parseConfirmationCodeUrl(sharedContext: sharedContext, url: url) {\\n                authContext.rootController.applyConfirmationCode(confirmationCode)\\n            } else if let context = context {\\n\",1],[\"                } else {\\n                    if let (peerId, threadId) = peerIdFromNotification(response.notification) {\\n                        var messageId: MessageId? = nil\\n                        if response.notification.request.content.categoryIdentifier == \\\"c\\\" || response.notification.request.content.categoryIdentifier == \\\"t\\\" {\\n                            messageId = messageIdFromNotification(peerId: peerId, notification: response.notification)\\n                        }\\n                        let storyId = storyIdFromNotification(peerId: peerId, notification: response.notification)\\n\",\"                } else {\\n                    if let (peerId, threadId) = peerIdFromNotification(response.notification) {\\n                        var messageId: MessageId? = nil\\n                        if response.notification.request.content.categoryIdentifier == \\\"c\\\" || response.notification.request.content.categoryIdentifier == \\\"ayu-c\\\" || response.notification.request.content.categoryIdentifier == \\\"t\\\" {\\n                            messageId = messageIdFromNotification(peerId: peerId, notification: response.notification)\\n                        }\\n                        let storyId = storyIdFromNotification(peerId: peerId, notification: response.notification)\\n\",1],[\"                    }\\n                }\\n                completionHandler()\\n            } else if response.actionIdentifier == \\\"reply\\\", let (peerId, threadId) = peerIdFromNotification(response.notification), let accountId = accountId {\\n                guard let response = response as? UNTextInputNotificationResponse, !response.userText.isEmpty else {\\n                    completionHandler()\\n\",\"                    }\\n                }\\n                completionHandler()\\n            } else if response.actionIdentifier == AyuGramBackgroundNotifier.pictureActionIdentifier {\\n                if let notifier = AyuGramBackgroundNotifier.current {\\n                    notifier.loadPicture(notification: response.notification, completion: completionHandler)\\n                } else {\\n                    completionHandler()\\n                }\\n            } else if response.actionIdentifier == \\\"reply\\\", let (peerId, threadId) = peerIdFromNotification(response.notification), let accountId = accountId {\\n                guard let response = response as? UNTextInputNotificationResponse, !response.userText.isEmpty else {\\n                    completionHandler()\\n\",1],[\"                        if result {\\n                            Queue.mainQueue().async {\\n                                let reply = UNTextInputNotificationAction(identifier: \\\"reply\\\", title: replyString, options: [], textInputButtonTitle: replyString, textInputPlaceholder: messagePlaceholderString)\\n                                                                    \\n                                let unknownMessageCategory: UNNotificationCategory\\n                                let repliableMessageCategory: UNNotificationCategory\\n\",\"                        if result {\\n                            Queue.mainQueue().async {\\n                                let reply = UNTextInputNotificationAction(identifier: \\\"reply\\\", title: replyString, options: [], textInputButtonTitle: replyString, textInputPlaceholder: messagePlaceholderString)\\n                                let ayuPicture = UNNotificationAction(identifier: AyuGramBackgroundNotifier.pictureActionIdentifier, title: AyuGramBackgroundNotifier.pictureActionTitle, options: [])\\n                                                                    \\n                                let unknownMessageCategory: UNNotificationCategory\\n                                let repliableMessageCategory: UNNotificationCategory\\n\",1],[\"                                    groupRepliableMediaMessageCategory,\\n                                    storyCategory,\\n                                    storyReactionCategory,\\n                                    callUnlockVideoCategory\\n                                ])\\n                                \\n                                Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"register for notifications: invoke registerForRemoteNotifications\\\")\\n\",\"                                    groupRepliableMediaMessageCategory,\\n                                    storyCategory,\\n                                    storyReactionCategory,\\n                                    callUnlockVideoCategory,\\n                                    UNNotificationCategory(identifier: \\\"ayu-r\\\", actions: [reply, ayuPicture], intentIdentifiers: [], hiddenPreviewsBodyPlaceholder: hiddenContentString, options: carPlayOptions),\\n                                    UNNotificationCategory(identifier: \\\"ayu-gr\\\", actions: [reply, ayuPicture], intentIdentifiers: [], hiddenPreviewsBodyPlaceholder: hiddenContentString, options: carPlayOptions),\\n                                    UNNotificationCategory(identifier: \\\"ayu-c\\\", actions: [ayuPicture], intentIdentifiers: [], hiddenPreviewsBodyPlaceholder: hiddenContentString, options: options)\\n                                ])\\n                                \\n                                Logger.shared.log(\\\"App \\\\(self.episodeId)\\\", \\\"register for notifications: invoke registerForRemoteNotifications\\\")\\n\",1],[\"    }\\n}\\n\\nprivate final class NavigationBarOverflowMenuReferenceSource: ContextReferenceContentSource {\\n    private let sourceView: UIView\\n\\n\",\"    }\\n}\\n\\n// MARK: Swiftgram\\n@available(iOS 13.0, *)\\nextension AppDelegate {\\n\\n    func setupIAP() {\\n        NotificationCenter.default.addObserver(forName: .SGIAPHelperPurchaseNotification, object: nil, queue: nil) { [weak self] notification in\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Got SGIAPHelperPurchaseNotification\\\")\\n            guard let strongSelf = self else { return }\\n            if let transactions = notification.object as? [SKPaymentTransaction] {\\n                let _ = (strongSelf.context.get()\\n                |> take(1)\\n                |> deliverOnMainQueue).start(next: { [weak strongSelf] context in\\n                    guard let veryStrongSelf = strongSelf else {\\n                        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Finishing transactions \\\\(transactions.map({ $0.transactionIdentifier ?? \\\"nil\\\" }).joined(separator: \\\", \\\"))\\\")\\n                        let defaultPaymentQueue = SKPaymentQueue.default()\\n                        for transaction in transactions {\\n                            defaultPaymentQueue.finishTransaction(transaction)\\n                        }\\n                        return\\n                    }\\n                    guard let context = context else {\\n                        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Empty app context (how?)\\\")\\n                        \\n                        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Finishing transactions \\\\(transactions.map({ $0.transactionIdentifier ?? \\\"nil\\\" }).joined(separator: \\\", \\\"))\\\")\\n                        let defaultPaymentQueue = SKPaymentQueue.default()\\n                        for transaction in transactions {\\n                            defaultPaymentQueue.finishTransaction(transaction)\\n                        }\\n                        return\\n                    }\\n                    SGLogger.shared.log(\\\"SGIAP\\\", \\\"Got context for SGIAPHelperPurchaseNotification\\\")\\n                    let _ = Task {\\n                        await veryStrongSelf.sendReceiptForVerification(primaryContext: context.context)\\n                        await veryStrongSelf.fetchSGStatus(primaryContext: context.context)\\n                        \\n                        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Finishing transactions \\\\(transactions.map({ $0.transactionIdentifier ?? \\\"nil\\\" }).joined(separator: \\\", \\\"))\\\")\\n                        let defaultPaymentQueue = SKPaymentQueue.default()\\n                        for transaction in transactions {\\n                            defaultPaymentQueue.finishTransaction(transaction)\\n                        }\\n                    }\\n                })\\n            } else {\\n                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Wrong object in SGIAPHelperPurchaseNotification\\\")\\n                #if DEBUG\\n                preconditionFailure(\\\"Wrong object in SGIAPHelperPurchaseNotification\\\")\\n                #endif\\n            }\\n        }\\n    }\\n    \\n    func getPrimaryContext(anyContext context: AccountContext, fallbackToCurrent: Bool = false) async -> AccountContext {\\n        var primaryUserId: Int64 = Int64(SGSimpleSettings.shared.primaryUserId) ?? 0\\n        if primaryUserId == 0 {\\n            primaryUserId = context.account.peerId.id._internalGetInt64Value()\\n        }\\n\\n        var primaryContext = try? await getContextForUserId(context: context, userId: primaryUserId).awaitable()\\n        if let primaryContext = primaryContext {\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Got primary context for user id: \\\\(primaryContext.account.peerId.id._internalGetInt64Value())\\\")\\n            return primaryContext\\n        } else {\\n            primaryContext = context\\n            let newPrimaryUserId = context.account.peerId.id._internalGetInt64Value()\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Primary context for user id \\\\(primaryUserId) is nil! Falling back to current context with user id: \\\\(newPrimaryUserId)\\\")\\n            return context\\n        }\\n    }\\n    \\n    func sendReceiptForVerification(primaryContext: AccountContext) async {\\n        guard let receiptData = getPurchaceReceiptData() else {\\n            return\\n        }\\n        \\n        let encodedReceiptData = receiptData.base64EncodedData(options: [])\\n\\n        var deviceToken: String?\\n        var apiToken: String?\\n        do {\\n            async let deviceTokenTask = getDeviceToken().awaitable()\\n            async let apiTokenTask = getSGApiToken(context: primaryContext).awaitable()\\n            \\n            (deviceToken, apiToken) = try await (deviceTokenTask, apiTokenTask)\\n        } catch {\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Error getting device token or API token: \\\\(error)\\\")\\n            return\\n        }\\n\\n        if let deviceToken, let apiToken {\\n            do {\\n                let _ = try await postSGReceipt(token: apiToken,\\n                                                deviceToken: deviceToken,\\n                                                encodedReceiptData: encodedReceiptData).awaitable()\\n            } catch let error as SignalCompleted {\\n                let _ = error\\n            } catch {\\n                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Error: \\\\(error)\\\")\\n            }\\n        }\\n    }\\n    \\n    func fetchSGStatus(primaryContext: AccountContext) async {\\n        // TODO(swiftgram): Stuck on getting shouldKeepConnection\\n        // Perhaps, we can drop on some timeout?\\n//        let currentShouldKeepConnection = await (primaryContext.account.network.shouldKeepConnection.get() |> take(1) |> deliverOnMainQueue).awaitable()\\n        guard !primaryContext.account.testingEnvironment else {\\n            return\\n        }\\n        let currentShouldKeepConnection = false\\n        let userId = primaryContext.account.peerId.id._internalGetInt64Value()\\n//        SGLogger.shared.log(\\\"SGIAP\\\", \\\"User id \\\\(userId) currently keeps connection: \\\\(currentShouldKeepConnection)\\\")\\n        if !currentShouldKeepConnection {\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Asking user id \\\\(userId) to keep connection: true\\\")\\n            primaryContext.account.network.shouldKeepConnection.set(.single(true))\\n        }\\n        // MARK: Swiftgram\\n        let sgIqtpQueryString = makeIqtpQuery(\\\"s\\\")\\n        //\\n        let iqtpResponse = try? await sgIqtpQuery(engine: primaryContext.engine, query: sgIqtpQueryString).awaitable()\\n        guard let iqtpResponse = iqtpResponse else {\\n            SGLogger.shared.log(\\\"SGIAP\\\", \\\"IQTP response is nil!\\\")\\n//            if !currentShouldKeepConnection {\\n//                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Setting user id \\\\(userId) keep connection back to false\\\")\\n//                primaryContext.account.network.shouldKeepConnection.set(.single(false))\\n//            }\\n            DispatchQueue.main.async {\\n                NotificationCenter.default.post(name: .SGIAPHelperValidationErrorNotification, object: nil, userInfo: [\\\"error\\\": \\\"PayWall.ValidationError.TryAgain\\\"])\\n            }\\n            return\\n        }\\n        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Got IQTP response: \\\\(iqtpResponse)\\\")\\n        let _ = try? await updateSGStatusInteractively(accountManager: primaryContext.sharedContext.accountManager, { value in\\n            var value = value\\n\\n            let newStatus: Int64\\n            if let status = Int64(iqtpResponse.value) {\\n                newStatus = status\\n            } else {\\n                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Can't parse IQTP response into status!\\\")\\n                newStatus = value.status // unparseable\\n            }\\n            \\n            let userId = primaryContext.account.peerId.id._internalGetInt64Value()\\n            if value.status != newStatus {\\n                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Updating \\\\(userId) status \\\\(value.status) -> \\\\(newStatus)\\\")\\n                if newStatus > 1 {\\n                    let stringUserId = String(userId)\\n                    if SGSimpleSettings.shared.primaryUserId != stringUserId {\\n                        SGLogger.shared.log(\\\"SGIAP\\\", \\\"Setting new primary user id: \\\\(userId)\\\")\\n                        SGSimpleSettings.shared.primaryUserId = stringUserId\\n                    }\\n                } else {\\n                    SGLogger.shared.log(\\\"SGIAP\\\", \\\"Status expired\\\")\\n                    DispatchQueue.main.async {\\n                        NotificationCenter.default.post(name: .SGIAPHelperValidationErrorNotification, object: nil, userInfo: [\\\"error\\\": \\\"PayWall.ValidationError.Expired\\\"])\\n                    }\\n                }\\n                value.status = newStatus\\n            } else {\\n                SGLogger.shared.log(\\\"SGIAP\\\", \\\"Status \\\\(value.status) for \\\\(userId) hasn't changed\\\")\\n                if newStatus < 2 {\\n                    DispatchQueue.main.async {\\n                        NotificationCenter.default.post(name: .SGIAPHelperValidationErrorNotification, object: nil, userInfo: [\\\"error\\\": \\\"PayWall.ValidationError.TryAgain\\\"])\\n                    }\\n                }\\n            }\\n            return value\\n        }).awaitable()\\n\\n//        if !currentShouldKeepConnection {\\n//            SGLogger.shared.log(\\\"SGIAP\\\", \\\"Setting user id \\\\(userId) keep connection back to false\\\")\\n//            primaryContext.account.network.shouldKeepConnection.set(.single(false))\\n//        }\\n    }\\n}\\n\\nprivate final class NavigationBarOverflowMenuReferenceSource: ContextReferenceContentSource {\\n    private let sourceView: UIView\\n\\n\",1]],\"submodules/TelegramUI/Sources/Chat/ChatControllerLoadDisplayNode.swift\":[[\"import Foundation\\nimport UIKit\\nimport SwiftSignalKit\\n\",\"import SGSimpleSettings\\nimport Foundation\\nimport UIKit\\nimport SwiftSignalKit\\n\",1],[\"                return\\n            }\\n            self.layoutActionOnViewTransitionAction = f\\n            \\n            if !enableSendAnimationV2 {\\n                self.chatDisplayNode.historyNode.pinToTopStableId = nil\\n\",\"                return\\n            }\\n            self.layoutActionOnViewTransitionAction = f\\n            self.ayuSendActionToken += 1\\n            var ayuGhostSchedule = AyuGramSettings.shared.extra.scheduleInGhost && AyuGramSettings.shared.snapshot.ghostMode\\n            if case .scheduledMessages = self.presentationInterfaceState.subject {\\n                ayuGhostSchedule = false\\n            }\\n            if ayuGhostSchedule {\\n                let token = self.ayuSendActionToken\\n                Queue.mainQueue().after(0.3, { [weak self] in\\n                    guard let self, self.ayuSendActionToken == token, self.layoutActionOnViewTransitionAction != nil else {\\n                        return\\n                    }\\n                    self.layoutActionOnViewTransitionAction = nil\\n                    self.chatDisplayNode.historyNode.layoutActionOnViewTransition = nil\\n                    f()\\n                })\\n            }\\n            \\n            if !enableSendAnimationV2 {\\n                self.chatDisplayNode.historyNode.pinToTopStableId = nil\\n\",1],[\"                        switch result {\\n                            case let .result(messageId):\\n                                if let messageId = messageId {\\n                                    strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)))\\n                                }\\n                            case .loading:\\n                                break\\n\",\"                        switch result {\\n                            case let .result(messageId):\\n                                if let messageId = messageId {\\n                                    if AyuGramSettings.shared.snapshot.suppressRead {\\n                                        let context = strongSelf.context\\n                                        let threadId = strongSelf.chatLocation.threadId\\n                                        strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)), completion: {\\n                                            context.account.viewTracker.updateMarkMentionsSeenForMessageIds(messageIds: Set([messageId]))\\n                                            Queue.mainQueue().after(2.0) {\\n                                                let _ = context.engine.messages.earliestUnseenPersonalMentionMessage(peerId: peerId, threadId: threadId).startStandalone()\\n                                            }\\n                                        })\\n                                    } else {\\n                                        strongSelf.navigateToMessage(from: nil, to: .id(messageId, NavigateToMessageParams(timestamp: nil, quote: nil)))\\n                                    }\\n                                }\\n                            case .loading:\\n                                break\\n\",1],[\"                                        strongSelf.chatDisplayNode.historyNode.displayUnseenReactionAnimationsAndMarkSeen(messageIds: [messageId])\\n                                        \\n                                        strongSelf.chatDisplayNode.historyNode.suspendReadingReactions = false\\n                                    })\\n                                }\\n                            case .loading:\\n\",\"                                        strongSelf.chatDisplayNode.historyNode.displayUnseenReactionAnimationsAndMarkSeen(messageIds: [messageId])\\n                                        \\n                                        strongSelf.chatDisplayNode.historyNode.suspendReadingReactions = false\\n                                        \\n                                        if AyuGramSettings.shared.snapshot.suppressRead {\\n                                            let context = strongSelf.context\\n                                            let threadId = strongSelf.chatLocation.threadId\\n                                            Queue.mainQueue().after(0.5) {\\n                                                context.account.viewTracker.updateMarkReactionsAndVotesSeenForMessageIds(messageIds: Set([messageId]))\\n                                            }\\n                                            Queue.mainQueue().after(2.5) {\\n                                                let _ = context.engine.messages.earliestUnseenPersonalReactionMessage(peerId: peerId, threadId: threadId).startStandalone()\\n                                            }\\n                                        }\\n                                    })\\n                                }\\n                            case .loading:\\n\",1],[\"                    }\\n                }\\n            }))\\n        }, forwardSelectedMessages: { [weak self] in\\n            if let strongSelf = self {\\n                strongSelf.commitPurposefulAction()\\n                if let forwardMessageIdsSet = strongSelf.presentationInterfaceState.interfaceState.selectionState?.selectedIds {\\n                    let forwardMessageIds = Array(forwardMessageIdsSet).sorted()\\n                    strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n                }\\n            }\\n        }, forwardCurrentForwardMessages: { [weak self] in\\n\",\"                    }\\n                }\\n            }))\\n        }, forwardSelectedMessages: { [weak self] mode in\\n            if let strongSelf = self {\\n                strongSelf.commitPurposefulAction()\\n                if let forwardMessageIdsSet = strongSelf.presentationInterfaceState.interfaceState.selectionState?.selectedIds {\\n                    let forwardMessageIds = Array(forwardMessageIdsSet).sorted()\\n                    // MARK: Swiftgram\\n                    if let mode = mode {\\n                        switch (mode) {\\n                        case \\\"toCloud\\\":\\n                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: false, openCloud: false, resetCurrent: true)\\n                        case \\\"hideNames\\\":\\n                            strongSelf.forwardMessages(forceHideNames: true, messageIds: forwardMessageIds, options: ChatInterfaceForwardOptionsState(hideNames: true, hideCaptions: false, unhideNamesOnCaptionChange: false))\\n                        default:\\n                            strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n                        }\\n                    } else {\\n                        strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n                    }\\n                }\\n            }\\n        }, forwardCurrentForwardMessages: { [weak self] in\\n\",1],[\"                    strongSelf.forwardMessages(messageIds: forwardMessageIds, options: strongSelf.presentationInterfaceState.interfaceState.forwardOptionsState, resetCurrent: true)\\n                }\\n            }\\n        }, forwardMessages: { [weak self] messages in\\n            if let strongSelf = self, !messages.isEmpty {\\n                guard !strongSelf.presentAccountFrozenInfoIfNeeded(delay: true) else {\\n                    return\\n\",\"                    strongSelf.forwardMessages(messageIds: forwardMessageIds, options: strongSelf.presentationInterfaceState.interfaceState.forwardOptionsState, resetCurrent: true)\\n                }\\n            }\\n        }, forwardMessages: { [weak self] messages, mode in\\n            if let strongSelf = self, !messages.isEmpty {\\n                guard !strongSelf.presentAccountFrozenInfoIfNeeded(delay: true) else {\\n                    return\\n\",1],[\"                \\n                strongSelf.commitPurposefulAction()\\n                let forwardMessageIds = messages.map { $0.id }.sorted()\\n                strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n            }\\n        }, updateForwardOptionsState: { [weak self] f in\\n            if let strongSelf = self {\\n\",\"                \\n                strongSelf.commitPurposefulAction()\\n                let forwardMessageIds = messages.map { $0.id }.sorted()\\n                // MARK: Swiftgram\\n                if let mode = mode {\\n                    switch (mode) {\\n                        case \\\"forwardMessagesToCloudWithNoNamesAndOpen\\\":\\n                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: true, openCloud: true)\\n                        case \\\"forwardMessagesToCloud\\\":\\n                            strongSelf.forwardMessagesToCloud(messageIds: forwardMessageIds, removeNames: false, openCloud: false)\\n                        case \\\"forwardMessagesWithNoNames\\\":\\n                            strongSelf.forwardMessages(forceHideNames: true, messageIds: forwardMessageIds, options: ChatInterfaceForwardOptionsState(hideNames: true, hideCaptions: false, unhideNamesOnCaptionChange: false))\\n                        default:\\n                            strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n                    }\\n                } else {\\n                    strongSelf.forwardMessages(messageIds: forwardMessageIds)\\n                }\\n\\n            }\\n        }, updateForwardOptionsState: { [weak self] f in\\n            if let strongSelf = self {\\n\",1]],\"submodules/TelegramUI/Sources/ChatController.swift\":[[\"import Foundation\\nimport UIKit\\nimport Postbox\\n\",\"import SGStrings\\nimport SGSimpleSettings\\nimport Foundation\\nimport UIKit\\nimport Postbox\\n\",1],[\"    var translationStateDisposable: Disposable?\\n    var premiumGiftSuggestionDisposable: Disposable?\\n    \\n    var currentSpeechHolder: SpeechSynthesizerHolder?\\n    \\n    var powerSavingMonitoringDisposable: Disposable?\\n\",\"    var translationStateDisposable: Disposable?\\n    var premiumGiftSuggestionDisposable: Disposable?\\n    \\n    // MARK: Swiftgram\\n    private var sgShowHiddenPinnedMessagesObserver: NSObjectProtocol?\\n    public var overlayTitle: String? {\\n         var title: String?\\n        if let threadInfo = self.contentData?.state.threadInfo {\\n             title = threadInfo.title\\n        } else if let peerView = self.contentData?.state.peerView {\\n             if let peer = peerViewMainPeer(peerView) {\\n                 title = EnginePeer(peer).displayTitle(strings: self.presentationData.strings, displayOrder: self.presentationData.nameDisplayOrder)\\n             }\\n         }\\n         return title\\n     }\\n    \\n    var currentSpeechHolder: SpeechSynthesizerHolder?\\n    \\n    var powerSavingMonitoringDisposable: Disposable?\\n\",1],[\"    }\\n    \\n    var layoutActionOnViewTransitionAction: (() -> Void)?\\n    \\n    var lastPostedScheduledMessagesToastTimestamp: Double = 0.0\\n    var postedScheduledMessagesEventsDisposable: Disposable?\\n\",\"    }\\n    \\n    var layoutActionOnViewTransitionAction: (() -> Void)?\\n    var ayuSendActionToken = 0\\n    \\n    var lastPostedScheduledMessagesToastTimestamp: Double = 0.0\\n    var postedScheduledMessagesEventsDisposable: Disposable?\\n\",1],[\"            navigationBarPresentationData = NavigationBarPresentationData(presentationData: self.presentationData, hideBackground: false, hideBadge: false, glassStyle: .default)\\n        }\\n        \\n        self.moreBarButton = MoreHeaderButton(color: self.presentationData.theme.chat.inputPanel.panelControlColor)\\n        self.moreBarButton.isUserInteractionEnabled = true\\n        \\n        super.init(context: context, navigationBarPresentationData: navigationBarPresentationData)\\n\",\"            navigationBarPresentationData = NavigationBarPresentationData(presentationData: self.presentationData, hideBackground: false, hideBadge: false, glassStyle: .default)\\n        }\\n        \\n        self.moreBarButton = MoreHeaderButton(color: AyuLegacyUI.isEnabled ? self.presentationData.theme.rootController.navigationBar.buttonColor : self.presentationData.theme.chat.inputPanel.panelControlColor)\\n        self.moreBarButton.isUserInteractionEnabled = true\\n        \\n        super.init(context: context, navigationBarPresentationData: navigationBarPresentationData)\\n\",1],[\"            if case .customChatContents = self.chatLocation {\\n                standalone = true\\n            }\\n            \\n            if let adAttribute = message.attributes.first(where: { $0 is AdMessageAttribute }) as? AdMessageAttribute {\\n                if let file = message.media.first(where: { $0 is TelegramMediaFile}) as? TelegramMediaFile, file.isVideo && !file.isAnimated {\\n\",\"            if case .customChatContents = self.chatLocation {\\n                standalone = true\\n            }\\n            if message.flags.contains(.AyuLocallyDeleted) || message.ayuHistory?.deletedAt != nil {\\n                standalone = true\\n            }\\n            \\n            if let adAttribute = message.attributes.first(where: { $0 is AdMessageAttribute }) as? AdMessageAttribute {\\n                if let file = message.media.first(where: { $0 is TelegramMediaFile}) as? TelegramMediaFile, file.isVideo && !file.isAnimated {\\n\",1],[\"        }, openPeer: { [weak self] peer, navigation, fromMessage, source in\\n\",\"        }, sgGetChatPredictedLang: { [weak self] in\\n            if let strongSelf = self {\\n                var result: String?\\n                if let chatPeerId = strongSelf.chatLocation.peerId {\\n                    result = SGSimpleSettings.shared.outgoingLanguageTranslation[SGSimpleSettings.makeOutgoingLanguageTranslationKey(accountId: strongSelf.context.account.peerId.id._internalGetInt64Value(), peerId: chatPeerId.id._internalGetInt64Value())]\\n                }\\n                return result ?? strongSelf.contentData?.state.predictedChatLanguage\\n            }\\n            return nil\\n        }, sgStartMessageEdit: { [weak self] message in\\n            if let strongSelf = self {\\n                if canEditMessage(context: strongSelf.context, limitsConfiguration: strongSelf.context.currentLimitsConfiguration.with { EngineConfiguration.Limits($0) }, message: message) {\\n                    strongSelf.interfaceInteraction?.setupEditMessage(message.id, { _ in })\\n                }\\n            }\\n        }, openPeer: { [weak self] peer, navigation, fromMessage, source in\\n\",1],[\"                return false\\n            }\\n            \\n            if let _ = strongSelf.presentationInterfaceState.slowmodeState, strongSelf.presentationInterfaceState.subject != .scheduledMessages {\\n                if let sourceView, let sourceRect {\\n                    strongSelf.interfaceInteraction?.displaySlowmodeTooltip(sourceView, sourceRect)\\n\",\"                return false\\n            }\\n            \\n            if AyuGramSettings.shared.extra.confirmStickers && !strongSelf.ayuSendConfirmed {\\n                strongSelf.ayuConfirmSend(text: \\\"Ayu.ConfirmSticker\\\", send: { [weak self] in\\n                    let _ = self?.controllerInteraction?.sendSticker(fileReference, silentPosting, schedule, query, clearInput, sourceView, sourceRect, sourceLayer, bubbleUpEmojiOrStickersets)\\n                })\\n                return false\\n            }\\n            \\n            if let _ = strongSelf.presentationInterfaceState.slowmodeState, strongSelf.presentationInterfaceState.subject != .scheduledMessages {\\n                if let sourceView, let sourceRect {\\n                    strongSelf.interfaceInteraction?.displaySlowmodeTooltip(sourceView, sourceRect)\\n\",1],[\"            }\\n        }, sendGif: { [weak self] fileReference, sourceView, sourceRect, silentPosting, schedule in\\n            if let strongSelf = self {\\n                if let _ = strongSelf.presentationInterfaceState.slowmodeState, strongSelf.presentationInterfaceState.subject != .scheduledMessages {\\n                    strongSelf.interfaceInteraction?.displaySlowmodeTooltip(sourceView, sourceRect)\\n                    return false\\n\",\"            }\\n        }, sendGif: { [weak self] fileReference, sourceView, sourceRect, silentPosting, schedule in\\n            if let strongSelf = self {\\n                if AyuGramSettings.shared.extra.confirmGifs && !strongSelf.ayuSendConfirmed {\\n                    strongSelf.ayuConfirmSend(text: \\\"Ayu.ConfirmGif\\\", send: { [weak self] in\\n                        let _ = self?.controllerInteraction?.sendGif(fileReference, sourceView, sourceRect, silentPosting, schedule)\\n                    })\\n                    return false\\n                }\\n                if let _ = strongSelf.presentationInterfaceState.slowmodeState, strongSelf.presentationInterfaceState.subject != .scheduledMessages {\\n                    strongSelf.interfaceInteraction?.displaySlowmodeTooltip(sourceView, sourceRect)\\n                    return false\\n\",1],[\"                return state.updatedInterfaceState({ $0.withUpdatedSelectedMessages(messageIds) })\\n            })\\n        }\\n    }\\n    \\n    required public init(coder aDecoder: NSCoder) {\\n\",\"                return state.updatedInterfaceState({ $0.withUpdatedSelectedMessages(messageIds) })\\n            })\\n        }\\n\\n        // MARK: Swiftgram\\n        self.sgShowHiddenPinnedMessagesObserver = NotificationCenter.default.addObserver(\\n            forName: NSNotification.Name(\\\"SGShowHiddenPinnedMessages\\\"),\\n            object: nil,\\n            queue: nil,\\n            using: { [weak self] notification in\\n                guard\\n                    let self = self,\\n                    let peerId = self.chatLocation.peerId,\\n                    let notificationPeerId = notification.object as? PeerId,\\n                    peerId == notificationPeerId\\n                else {\\n                    return\\n                }\\n\\n                self.updateChatPresentationInterfaceState(animated: true, interactive: true, {\\n                    $0.updatedInterfaceState {\\n                        $0.withUpdatedMessageActionsState { value in\\n                            var value = value\\n                            value.closedPinnedMessageId = nil\\n                            return value\\n                        }\\n                    }\\n                })\\n            }\\n        )\\n    }\\n    \\n    required public init(coder aDecoder: NSCoder) {\\n\",1],[\"    deinit {\\n\",\"    deinit {\\n        if let observer = sgShowHiddenPinnedMessagesObserver { NotificationCenter.default.removeObserver(observer) }\\n\",1],[\"        let presentationTheme: PresentationTheme\\n        if let forcedNavigationBarTheme = self.forcedNavigationBarTheme {\\n            presentationTheme = forcedNavigationBarTheme\\n            navigationBarTheme = NavigationBarTheme(rootControllerTheme: forcedNavigationBarTheme, hideBadge: true, edgeEffectColor: .clear, glassStyle: self.presentationInterfaceState.preferredGlassType == .clear ? .clear : .default)\\n        } else {\\n            presentationTheme = self.presentationData.theme\\n            navigationBarTheme = NavigationBarTheme(rootControllerTheme: self.presentationData.theme, hideBadge: false, edgeEffectColor: .clear, glassStyle: self.presentationInterfaceState.preferredGlassType == .clear ? .clear : .default)\\n        }\\n        \\n        self.navigationBar?.updatePresentationData(NavigationBarPresentationData(theme: navigationBarTheme, strings: NavigationBarStrings(presentationStrings: self.presentationData.strings)), transition: .immediate)\\n        \\n        self.moreBarButton.updateColor(color: presentationTheme.chat.inputPanel.panelControlColor)\\n    }\\n    \\n    /// The chat's pinned list: `.unresolved` until it has answered, i.e. the history has loaded and the `.pinned`\\n\",\"        let presentationTheme: PresentationTheme\\n        if let forcedNavigationBarTheme = self.forcedNavigationBarTheme {\\n            presentationTheme = forcedNavigationBarTheme\\n            navigationBarTheme = NavigationBarTheme(rootControllerTheme: forcedNavigationBarTheme, hideBadge: true, edgeEffectColor: .clear, glassStyle: self.presentationInterfaceState.preferredGlassType == .clear ? .clear : .default, legacyHidesBackground: false)\\n        } else {\\n            presentationTheme = self.presentationData.theme\\n            navigationBarTheme = NavigationBarTheme(rootControllerTheme: self.presentationData.theme, hideBadge: false, edgeEffectColor: .clear, glassStyle: self.presentationInterfaceState.preferredGlassType == .clear ? .clear : .default, legacyHidesBackground: false)\\n        }\\n        \\n        self.navigationBar?.updatePresentationData(NavigationBarPresentationData(theme: navigationBarTheme, strings: NavigationBarStrings(presentationStrings: self.presentationData.strings)), transition: .immediate)\\n        \\n        self.moreBarButton.updateColor(color: AyuLegacyUI.isEnabled ? presentationTheme.rootController.navigationBar.buttonColor : presentationTheme.chat.inputPanel.panelControlColor)\\n    }\\n    \\n    /// The chat's pinned list: `.unresolved` until it has answered, i.e. the history has loaded and the `.pinned`\\n\",1],[\"        |> distinctUntilChanged\\n    }\\n\\n    var storedAnimateFromSnapshotState: ChatControllerNode.SnapshotState?\\n\\n    func animateFromPreviousController(snapshotState: ChatControllerNode.SnapshotState) {\\n\",\"        |> distinctUntilChanged\\n    }\\n\\n    var ayuSendConfirmed = false\\n\\n    func ayuConfirmSend(text: String, send: @escaping () -> Void) {\\n        let locale = self.presentationData.strings.baseLanguageCode\\n        self.present(textAlertController(context: self.context, title: nil, text: i18n(text, locale), actions: [\\n            TextAlertAction(type: .genericAction, title: self.presentationData.strings.Common_Cancel, action: {}),\\n            TextAlertAction(type: .defaultAction, title: i18n(\\\"Ayu.Send\\\", locale), action: { [weak self] in\\n                guard let self else {\\n                    return\\n                }\\n                self.ayuSendConfirmed = true\\n                send()\\n                self.ayuSendConfirmed = false\\n            })\\n        ]), in: .window(.root))\\n    }\\n\\n    var storedAnimateFromSnapshotState: ChatControllerNode.SnapshotState?\\n\\n    func animateFromPreviousController(snapshotState: ChatControllerNode.SnapshotState) {\\n\",1],[\"                    // visible in the foreground, so a recording started behind a covering screen or while\\n                    // backgrounded is still reported once the chat comes into view.\\n                    if let strongSelf = self, strongSelf.isApplicationInForegroundValue, strongSelf.traceVisibility() {\\n                        let _ = strongSelf.context.engine.messages.addSecretChatMessageScreenshot(peerId: peerId).startStandalone()\\n                        return true\\n                    } else {\\n                        return false\\n\",\"                    // visible in the foreground, so a recording started behind a covering screen or while\\n                    // backgrounded is still reported once the chat comes into view.\\n                    if let strongSelf = self, strongSelf.isApplicationInForegroundValue, strongSelf.traceVisibility() {\\n                        if !ayuGramSuppressesScreenshotNotices() {\\n                            let _ = strongSelf.context.engine.messages.addSecretChatMessageScreenshot(peerId: peerId).startStandalone()\\n                        }\\n                        return true\\n                    } else {\\n                        return false\\n\",1],[\"        self.didAppear = true\\n\",\"        self.didAppear = true\\n        if let peerId = self.chatLocation.peerId {\\n            NotificationCenter.default.post(name: Notification.Name(\\\"AyuGramChatOpened\\\"), object: nil, userInfo: [\\\"peerId\\\": peerId])\\n        }\\n\",1],[\"        super.viewWillDisappear(animated)\\n        self.forwardSideListAppearance(.willDisappear, animated: animated)\\n\\n        self.walletTransferAnimationsVisible = false\\n        \\n        if #available(iOS 18.0, *) {\\n\",\"        super.viewWillDisappear(animated)\\n        self.forwardSideListAppearance(.willDisappear, animated: animated)\\n\\n        if let peerId = self.chatLocation.peerId {\\n            NotificationCenter.default.post(name: Notification.Name(\\\"AyuGramChatClosed\\\"), object: nil, userInfo: [\\\"peerId\\\": peerId])\\n        }\\n\\n        self.walletTransferAnimationsVisible = false\\n        \\n        if #available(iOS 18.0, *) {\\n\",1],[\"    }\\n    \\n    func displayMediaRecordingTooltip() {\\n        guard let peer = self.presentationInterfaceState.renderedPeer?.peer else {\\n            return\\n        }\\n\",\"    }\\n    \\n    func displayMediaRecordingTooltip() {\\n        if ({ return true })() { return } // MARK: Swiftgram\\n        guard let peer = self.presentationInterfaceState.renderedPeer?.peer else {\\n            return\\n        }\\n\",1]]}")
REVIEWED.update(_batch_eleven_json.loads("{\"submodules/TelegramUI/Components/Gifts/GiftViewScreen/Sources/GiftViewScreen.swift\":[\"12449e116790ffb6e850b086f426fb8475db77c0\",\"a6a0e889e37632fb12fe36f287b8aa8bd36c47b3\"],\"submodules/TelegramUI/Components/PeerInfo/PeerInfoScreen/Sources/PeerInfoProfileItems.swift\":[\"5483d9962dc760563b4e3112e43a35194d9f9366\",\"7dcf0dc078351fe5d565bbcfeb611a12b2f7aead\"],\"submodules/TelegramUI/Sources/AppDelegate.swift\":[\"dcc8d839c91280ad01580368a51f63b535a055f3\",\"6444271d57e366de89bc3974befc5873eccec2cc\"],\"submodules/TelegramUI/Sources/Chat/ChatControllerLoadDisplayNode.swift\":[\"fa02c8936542eaa07ed5d96b45edd5e763afa2db\",\"bacb57f896e28794fef4e58b8f6855cb38784717\"],\"submodules/TelegramUI/Sources/ChatController.swift\":[\"d4468d9dc9df330631ab98b43d4607e305f7368b\",\"51ea8df48173b5d055124954a6daafd2b450f026\"]}"))
_batch_eleven_previous = transform

def transform(path, local, upstream):
    if path not in _BATCH_ELEVEN:
        return _batch_eleven_previous(path, local, upstream)
    for old, new, count in _BATCH_ELEVEN[path]:
        upstream = replace(upstream, old, new, n=count)
    return upstream
