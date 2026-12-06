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
