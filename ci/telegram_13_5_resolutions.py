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
