#import <UIKit/UIKit.h>
#import <os/log.h>
#import "RGLabPreferences.h"

static BOOL RGIsSettingsController(UIViewController *controller) {
    // Verified against TelegramRootController and PeerInfoScreenImpl: the account
    // settings instance receives a localized tabBarItem title, ordinary peers do not.
    NSString *name = NSStringFromClass(controller.class);
    if (![name hasSuffix:@".PeerInfoScreenImpl"] && ![name isEqualToString:@"PeerInfoScreenImpl"]) return NO;
    NSString *title = controller.tabBarItem.title;
    return [title isEqualToString:@"Settings"] || [title isEqualToString:@"Настройки"];
}

static BOOL RGSettingsVisible(UIWindow *window) {
    if (!window || window.hidden || window.alpha < 0.01) return NO;
    CGRect bounds = window.bounds;
    // Inspect only the controller owning the visible settings screen, not chat
    // contents or private Swift fields. Use several points in the content area.
    for (NSNumber *x in @[@0.25, @0.5, @0.75]) {
        for (NSNumber *y in @[@0.3, @0.5, @0.7]) {
            CGPoint point = CGPointMake(CGRectGetMinX(bounds) + CGRectGetWidth(bounds) * x.doubleValue,
                                        CGRectGetMinY(bounds) + CGRectGetHeight(bounds) * y.doubleValue);
            UIResponder *responder = [window hitTest:point withEvent:nil];
            for (NSUInteger i = 0; responder && i < 80; i++, responder = responder.nextResponder) {
                if ([responder isKindOfClass:UIViewController.class]) {
                    UIViewController *controller = (UIViewController *)responder;
                    if (RGIsSettingsController(controller) && controller.viewIfLoaded.window == window) return YES;
                }
            }
        }
    }
    return NO;
}

@interface RGLabWindow : UIWindow
@property(nonatomic, weak) UIButton *labButton;
@property(nonatomic, weak) UIView *panel;
@end
@implementation RGLabWindow
- (BOOL)canBecomeKeyWindow { return NO; }
- (UIView *)hitTest:(CGPoint)point withEvent:(UIEvent *)event {
    if (self.hidden || !self.userInteractionEnabled || self.alpha < 0.01) return nil;
    UIView *panel = self.panel;
    if (panel && !panel.hidden && panel.alpha >= 0.01) {
        UIView *hit = [panel hitTest:[panel convertPoint:point fromView:self] withEvent:event];
        if (hit) return hit;
    }
    UIButton *button = self.labButton;
    if (button && !button.hidden && button.alpha >= 0.01)
        return [button hitTest:[button convertPoint:point fromView:self] withEvent:event];
    return nil;
}
@end

@interface RGLabController : NSObject
@property(nonatomic, strong) RGLabWindow *overlay;
@property(nonatomic, strong) UIButton *button;
@property(nonatomic, strong) UIView *panel;
@property(nonatomic, strong) UISwitch *demo;
@property(nonatomic, strong) UISwitch *haptics;
@property(nonatomic, strong) UISegmentedControl *accent;
@property(nonatomic, strong) UILabel *status;
@property(nonatomic, strong) UIButton *searchProvider;
@property(nonatomic, strong) UIButton *searchButton;
- (void)openSearch:(UIButton *)sender;
- (void)updateSearchProvider;
@property(nonatomic, strong) RGLabPreferences *preferences;
@property(nonatomic, strong) NSTimer *timer;
@property(nonatomic, weak) UIWindow *lastHost;
@property(nonatomic) NSUInteger missedVisibilityChecks;
+ (instancetype)shared;
- (void)start;
- (void)updateVisibility;
- (void)buildForScene:(UIWindowScene *)scene;
- (void)openMenu:(UIButton *)sender;
- (void)changed:(UIControl *)sender;
- (void)reset:(UIButton *)sender;
- (void)closeMenu:(UIButton *)sender;
- (void)refresh;
@end

static UIButton *RGActionButton(NSString *title, UIColor *color) {
    UIButton *button = [UIButton buttonWithType:UIButtonTypeSystem];
    [button setTitle:title forState:UIControlStateNormal];
    [button setTitleColor:color forState:UIControlStateNormal];
    button.titleLabel.font = [UIFont boldSystemFontOfSize:15.0];
    [button.heightAnchor constraintGreaterThanOrEqualToConstant:44.0].active = YES;
    return button;
}

static UIView *RGSwitchRow(NSString *title, UISwitch *control) {
    UILabel *label = [UILabel new];
    label.text = title;
    label.textColor = UIColor.labelColor;
    label.font = [UIFont systemFontOfSize:15.0];
    label.numberOfLines = 0;
    [label setContentHuggingPriority:UILayoutPriorityDefaultLow forAxis:UILayoutConstraintAxisHorizontal];
    [control setContentHuggingPriority:UILayoutPriorityRequired forAxis:UILayoutConstraintAxisHorizontal];
    control.accessibilityLabel = title;
    UIStackView *row = [[UIStackView alloc] initWithArrangedSubviews:@[label, control]];
    row.axis = UILayoutConstraintAxisHorizontal;
    row.alignment = UIStackViewAlignmentCenter;
    row.spacing = 12.0;
    [row.heightAnchor constraintGreaterThanOrEqualToConstant:44.0].active = YES;
    return row;
}

@implementation RGLabController
+ (instancetype)shared {
    static RGLabController *instance;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ instance = [RGLabController new]; });
    return instance;
}

- (void)start {
    if (self.timer) return;
    self.preferences = [[RGLabPreferences alloc] initWithDefaults:NSUserDefaults.standardUserDefaults];
    self.timer = [NSTimer timerWithTimeInterval:0.65 repeats:YES block:^(NSTimer *timer) {
        [[RGLabController shared] updateVisibility];
    }];
    [NSRunLoop.mainRunLoop addTimer:self.timer forMode:NSRunLoopCommonModes];
    [self updateVisibility];
}

- (void)updateVisibility {
    UIApplication *app = UIApplication.sharedApplication;
    UIWindow *host = nil;
    if (app.applicationState == UIApplicationStateActive) {
        for (UIScene *scene in app.connectedScenes) {
            if (![scene isKindOfClass:UIWindowScene.class] ||
                scene.activationState != UISceneActivationStateForegroundActive) continue;
            for (UIWindow *window in ((UIWindowScene *)scene).windows) {
                if (window.isKeyWindow && window.rootViewController &&
                    ![window isKindOfClass:RGLabWindow.class]) { host = window; break; }
            }
            if (host) break;
        }
    }
    // A non-key overlay must not displace Telegram's window. UIKit can briefly
    // report no key window while changing its responder or scene state.
    if (app.applicationState != UIApplicationStateActive) {
        self.missedVisibilityChecks = 0;
        self.panel.hidden = YES;
        if (!self.overlay.hidden) self.overlay.hidden = YES;
        return;
    }
    if (!host && self.lastHost.windowScene.activationState == UISceneActivationStateForegroundActive && !self.lastHost.hidden) {
        host = self.lastHost;
    }
    if (host) self.lastHost = host;
    if (!host || !RGSettingsVisible(host)) {
        // Do not close a panel after a single transient failed hit-test.
        // Require three consecutive misses before hiding the settings entry.
        self.missedVisibilityChecks += 1;
        if (self.missedVisibilityChecks < 3) return;
        self.missedVisibilityChecks = 3;
        self.panel.hidden = YES;
        if (!self.overlay.hidden) self.overlay.hidden = YES;
        return;
    }
    self.missedVisibilityChecks = 0;
    if (!self.overlay || self.overlay.windowScene != host.windowScene) [self buildForScene:host.windowScene];
    if (self.overlay.hidden) self.overlay.hidden = NO;
}

- (void)buildForScene:(UIWindowScene *)scene {
    self.overlay.hidden = YES;
    self.overlay = [[RGLabWindow alloc] initWithWindowScene:scene];
    self.overlay.windowLevel = UIWindowLevelNormal + 1.0;
    self.overlay.backgroundColor = UIColor.clearColor;
    UIViewController *root = [UIViewController new];
    root.view.backgroundColor = UIColor.clearColor;
    self.overlay.rootViewController = root;
    UIView *view = root.view;
    UIButton *button = [UIButton buttonWithType:UIButtonTypeSystem];
    self.button = button;
    self.overlay.labButton = button;
    button.translatesAutoresizingMaskIntoConstraints = NO;
    button.layer.cornerRadius = 16.0;
    button.titleLabel.font = [UIFont boldSystemFontOfSize:13.0];
    [button setTitleColor:UIColor.whiteColor forState:UIControlStateNormal];
    button.accessibilityLabel = @"Настройки RUSGRAM Lab";
    [button addTarget:self action:@selector(openMenu:) forControlEvents:UIControlEventTouchUpInside];
    [view addSubview:button];

    UIView *panel = [UIView new];
    self.panel = panel;
    self.overlay.panel = panel;
    panel.translatesAutoresizingMaskIntoConstraints = NO;
    panel.backgroundColor = UIColor.secondarySystemBackgroundColor;
    panel.layer.cornerRadius = 18.0;
    panel.hidden = YES;
    [view addSubview:panel];

    UILabel *title = [UILabel new];
    title.text = @"RUSGRAM Lab";
    title.font = [UIFont boldSystemFontOfSize:21.0];
    title.textColor = UIColor.labelColor;
    title.textAlignment = NSTextAlignmentCenter;
    self.status = [UILabel new];
    self.status.font = [UIFont systemFontOfSize:13.0];
    self.status.textColor = UIColor.secondaryLabelColor;
    self.status.numberOfLines = 0;
    self.status.textAlignment = NSTextAlignmentCenter;

    self.demo = [UISwitch new];
    self.haptics = [UISwitch new];
    self.accent = [[UISegmentedControl alloc] initWithItems:@[@"Синий", @"Зелёный", @"Фиолетовый"]];
    self.accent.accessibilityLabel = @"Цвет меню";
    for (UIControl *control in @[self.demo, self.haptics, self.accent]) {
        [control addTarget:self action:@selector(changed:) forControlEvents:UIControlEventValueChanged];
    }
    UILabel *colorTitle = [UILabel new];
    colorTitle.text = @"Цвет меню";
    colorTitle.textColor = UIColor.secondaryLabelColor;
    colorTitle.font = [UIFont systemFontOfSize:13.0];

    UIButton *reset = RGActionButton(@"Сбросить настройки Lab", UIColor.systemRedColor);
    [reset addTarget:self action:@selector(reset:) forControlEvents:UIControlEventTouchUpInside];
    UIButton *close = RGActionButton(@"Готово", UIColor.systemBlueColor);
    [close addTarget:self action:@selector(closeMenu:) forControlEvents:UIControlEventTouchUpInside];
    self.searchProvider = RGActionButton(@"Поисковик", UIColor.systemBlueColor);
    self.searchProvider.showsMenuAsPrimaryAction = YES;
    self.searchButton = RGActionButton(@"Поиск в интернете", UIColor.systemBlueColor);
    [self.searchButton addTarget:self action:@selector(openSearch:) forControlEvents:UIControlEventTouchUpInside];
    UILabel *version = [UILabel new];
    version.text = [NSString stringWithFormat:@"Lab 6 · Telegram %@",
        [NSBundle.mainBundle objectForInfoDictionaryKey:@"CFBundleShortVersionString"] ?: @"—"];
    version.font = [UIFont systemFontOfSize:12.0];
    version.textColor = UIColor.tertiaryLabelColor;
    version.textAlignment = NSTextAlignmentCenter;
    UIStackView *stack = [[UIStackView alloc] initWithArrangedSubviews:@[
        title, self.status, RGSwitchRow(@"Демонстрация", self.demo),
        RGSwitchRow(@"Тактильный отклик", self.haptics), colorTitle, self.accent, self.searchProvider, self.searchButton, reset, close, version
    ]];
    stack.axis = UILayoutConstraintAxisVertical;
    stack.spacing = 7.0;
    stack.translatesAutoresizingMaskIntoConstraints = NO;
    [panel addSubview:stack];
    [NSLayoutConstraint activateConstraints:@[
        [button.trailingAnchor constraintEqualToAnchor:view.safeAreaLayoutGuide.trailingAnchor constant:-12.0],
        [button.topAnchor constraintEqualToAnchor:view.safeAreaLayoutGuide.topAnchor constant:54.0],
        [button.widthAnchor constraintEqualToConstant:128.0],
        [button.heightAnchor constraintEqualToConstant:44.0],
        [panel.trailingAnchor constraintEqualToAnchor:button.trailingAnchor],
        [panel.leadingAnchor constraintGreaterThanOrEqualToAnchor:view.safeAreaLayoutGuide.leadingAnchor constant:12.0],
        [panel.topAnchor constraintEqualToAnchor:button.bottomAnchor constant:8.0],
        [panel.widthAnchor constraintLessThanOrEqualToConstant:340.0],
        [stack.leadingAnchor constraintEqualToAnchor:panel.leadingAnchor constant:16.0],
        [stack.trailingAnchor constraintEqualToAnchor:panel.trailingAnchor constant:-16.0],
        [stack.topAnchor constraintEqualToAnchor:panel.topAnchor constant:16.0],
        [stack.bottomAnchor constraintEqualToAnchor:panel.bottomAnchor constant:-12.0]
    ]];
    [self refresh];
}

- (void)refresh {
    NSArray<UIColor *> *colors = @[UIColor.systemBlueColor, UIColor.systemGreenColor, UIColor.systemPurpleColor];
    UIColor *color = colors[self.preferences.accent];
    [self.button setTitle:self.preferences.demoEnabled ? @"LAB · ВКЛ" : @"RUSGRAM Lab" forState:UIControlStateNormal];
    self.button.backgroundColor = color;
    self.status.text = self.preferences.demoEnabled ? @"Демонстрация включена. Настройки сохранены." : @"Демонстрация выключена.";
    self.demo.onTintColor = color;
    self.haptics.onTintColor = color;
    self.accent.selectedSegmentTintColor = color;
    self.demo.on = self.preferences.demoEnabled;
    self.haptics.on = self.preferences.hapticsEnabled;
    self.accent.selectedSegmentIndex = self.preferences.accent;
    [self updateSearchProvider];
}

- (void)updateSearchProvider {
    NSArray<NSString *> *names = [RGLabPreferences searchEngineNames];
    NSMutableArray<UIAction *> *actions = [NSMutableArray new];
    __weak typeof(self) weakSelf = self;
    for (NSInteger i = 0; i < (NSInteger)names.count; i++) {
        UIAction *action = [UIAction actionWithTitle:names[i] image:nil identifier:nil handler:^(__kindof UIAction *selected) {
            (void)selected;
            typeof(self) strongSelf = weakSelf;
            if (!strongSelf) return;
            strongSelf.preferences.searchEngine = i;
            [strongSelf updateSearchProvider];
        }];
        action.state = i == self.preferences.searchEngine ? UIMenuElementStateOn : UIMenuElementStateOff;
        [actions addObject:action];
    }
    [self.searchProvider setTitle:[@"Поисковик: " stringByAppendingString:names[self.preferences.searchEngine]] forState:UIControlStateNormal];
    self.searchProvider.menu = [UIMenu menuWithTitle:@"Поисковая система" children:actions];
}

- (void)openSearch:(UIButton *)sender {
    (void)sender;
    UIWindow *host = self.lastHost;
    UIViewController *presenter = host.rootViewController;
    if (!presenter || presenter.viewIfLoaded.window != host) return;
    while (presenter.presentedViewController) presenter = presenter.presentedViewController;
    if ([presenter isKindOfClass:UIAlertController.class] || presenter.isBeingDismissed) return;
    self.panel.hidden = YES;
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:@"Поиск в интернете"
        message:@"Запрос будет отправлен выбранному поисковику после подтверждения."
        preferredStyle:UIAlertControllerStyleAlert];
    [alert addTextFieldWithConfigurationHandler:^(UITextField *field) {
        field.placeholder = @"Введите запрос";
        field.clearButtonMode = UITextFieldViewModeWhileEditing;
    }];
    [alert addAction:[UIAlertAction actionWithTitle:@"Отмена" style:UIAlertActionStyleCancel handler:nil]];
    __weak UIAlertController *weakAlert = alert;
    [alert addAction:[UIAlertAction actionWithTitle:@"Найти" style:UIAlertActionStyleDefault handler:^(UIAlertAction *action) {
        (void)action;
        NSURL *url = [self.preferences searchURLForQuery:weakAlert.textFields.firstObject.text ?: @""];
        if (url) [UIApplication.sharedApplication openURL:url options:@{} completionHandler:nil];
    }]];
    [presenter presentViewController:alert animated:YES completion:nil];
}

- (void)feedback {
    if (self.preferences.hapticsEnabled) {
        UISelectionFeedbackGenerator *generator = [UISelectionFeedbackGenerator new];
        [generator selectionChanged];
    }
}
- (void)openMenu:(UIButton *)sender {
    self.missedVisibilityChecks = 0;
    self.panel.hidden = !self.panel.hidden;
    [self refresh];
    [self feedback];
}
- (void)changed:(UIControl *)sender {
    if (sender == self.demo) self.preferences.demoEnabled = self.demo.isOn;
    else if (sender == self.haptics) self.preferences.hapticsEnabled = self.haptics.isOn;
    else if (sender == self.accent) self.preferences.accent = self.accent.selectedSegmentIndex;
    [self refresh];
    [self feedback];
}
- (void)reset:(UIButton *)sender {
    [self.preferences reset];
    [self refresh];
    [self feedback];
}
- (void)closeMenu:(UIButton *)sender {
    self.panel.hidden = YES;
    [self feedback];
}
@end

__attribute__((constructor))
static void RGInitialize(void) {
    os_log(OS_LOG_DEFAULT, "RuslanGram dylib: Lab 6 loaded");
    dispatch_async(dispatch_get_main_queue(), ^{
        [[RGLabController shared] start];
    });
}
