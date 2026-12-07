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
