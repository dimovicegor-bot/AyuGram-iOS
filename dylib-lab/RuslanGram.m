#import <UIKit/UIKit.h>
#import <os/log.h>

static NSString *const RGSettingKey = @"RuslanGramLab.demoEnabled";

static BOOL RGEnabled(void) {
    return [NSUserDefaults.standardUserDefaults boolForKey:RGSettingKey];
}

// An independent non-key window avoids Telegram's custom window hit testing.
// Only our own controls accept touches; everything else passes through.
@interface RGLabWindow : UIWindow
@property(nonatomic, weak) UIButton *labButton;
@property(nonatomic, weak) UIView *panel;
@end

@implementation RGLabWindow
- (UIView *)hitTest:(CGPoint)point withEvent:(UIEvent *)event {
    if (self.hidden || !self.userInteractionEnabled || self.alpha < 0.01) return nil;
    UIView *panel = self.panel;
    if (panel && !panel.hidden && panel.alpha >= 0.01) {
        CGPoint local = [panel convertPoint:point fromView:self];
        UIView *hit = [panel hitTest:local withEvent:event];
        if (hit) return hit;
    }
    UIButton *button = self.labButton;
    if (button && !button.hidden && button.alpha >= 0.01) {
        CGPoint local = [button convertPoint:point fromView:self];
        return [button hitTest:local withEvent:event];
    }
    return nil;
}
@end

@interface RGLabController : NSObject
@property(nonatomic, strong) RGLabWindow *overlay;
@property(nonatomic, strong) UIButton *button;
@property(nonatomic, strong) UIView *panel;
@property(nonatomic, strong) UILabel *status;
@property(nonatomic, strong) UIButton *toggle;
+ (instancetype)shared;
- (void)installMenu;
- (void)openMenu:(UIButton *)sender;
- (void)toggleDemo:(UIButton *)sender;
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

@implementation RGLabController
+ (instancetype)shared {
    static RGLabController *instance;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ instance = [RGLabController new]; });
    return instance;
}

- (void)refresh {
    BOOL enabled = RGEnabled();
    [self.button setTitle:enabled ? @"LAB ON" : @"LAB" forState:UIControlStateNormal];
    self.button.backgroundColor = enabled ? UIColor.systemGreenColor : UIColor.systemBlueColor;
    self.status.text = enabled ? @"Demo: ON. Setting stored locally." : @"Demo: OFF. Toggle to test the dylib.";
    [self.toggle setTitle:enabled ? @"Disable demo" : @"Enable demo" forState:UIControlStateNormal];
}

- (void)installMenu {
    UIApplication *app = UIApplication.sharedApplication;
    if (app.applicationState != UIApplicationStateActive) return;
    UIWindowScene *activeScene = nil;
    for (UIScene *scene in app.connectedScenes) {
        if (![scene isKindOfClass:UIWindowScene.class] ||
            scene.activationState != UISceneActivationStateForegroundActive) continue;
        for (UIWindow *window in ((UIWindowScene *)scene).windows) {
            if (window.isKeyWindow && window.rootViewController &&
                ![window isKindOfClass:RGLabWindow.class]) {
                activeScene = (UIWindowScene *)scene;
                break;
            }
        }
        if (activeScene) break;
    }
    if (!activeScene) return;
    if (self.overlay && self.overlay.windowScene == activeScene) {
        self.overlay.hidden = NO;
        [self refresh];
        return;
    }
    self.overlay.hidden = YES;
    self.overlay = [[RGLabWindow alloc] initWithWindowScene:activeScene];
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
    button.layer.cornerRadius = 22.0;
    button.titleLabel.font = [UIFont boldSystemFontOfSize:13.0];
    [button setTitleColor:UIColor.whiteColor forState:UIControlStateNormal];
    button.accessibilityLabel = @"RuslanGram Lab settings";
    [button addTarget:self action:@selector(openMenu:) forControlEvents:UIControlEventTouchUpInside];
    [view addSubview:button];

    UIView *panel = [UIView new];
    self.panel = panel;
    self.overlay.panel = panel;
    panel.translatesAutoresizingMaskIntoConstraints = NO;
    panel.backgroundColor = UIColor.secondarySystemBackgroundColor;
    panel.layer.cornerRadius = 16.0;
    panel.hidden = YES;
    [view addSubview:panel];

    UILabel *title = [UILabel new];
    title.text = @"RUSGRAM LAB";
    title.font = [UIFont boldSystemFontOfSize:18.0];
    title.textColor = UIColor.labelColor;
    title.textAlignment = NSTextAlignmentCenter;
    UILabel *status = [UILabel new];
    self.status = status;
    status.font = [UIFont systemFontOfSize:14.0];
    status.textColor = UIColor.secondaryLabelColor;
    status.numberOfLines = 0;
    status.textAlignment = NSTextAlignmentCenter;
    self.toggle = RGActionButton(@"Enable demo", UIColor.systemBlueColor);
    [self.toggle addTarget:self action:@selector(toggleDemo:) forControlEvents:UIControlEventTouchUpInside];
    UIButton *close = RGActionButton(@"Close", UIColor.secondaryLabelColor);
    [close addTarget:self action:@selector(closeMenu:) forControlEvents:UIControlEventTouchUpInside];
    UIStackView *stack = [[UIStackView alloc] initWithArrangedSubviews:@[title, status, self.toggle, close]];
    stack.axis = UILayoutConstraintAxisVertical;
    stack.spacing = 8.0;
    stack.translatesAutoresizingMaskIntoConstraints = NO;
    [panel addSubview:stack];
    [NSLayoutConstraint activateConstraints:@[
        [button.trailingAnchor constraintEqualToAnchor:view.safeAreaLayoutGuide.trailingAnchor constant:-12.0],
        [button.topAnchor constraintEqualToAnchor:view.safeAreaLayoutGuide.topAnchor constant:56.0],
        [button.widthAnchor constraintEqualToConstant:84.0],
        [button.heightAnchor constraintEqualToConstant:44.0],
        [panel.trailingAnchor constraintEqualToAnchor:button.trailingAnchor],
        [panel.topAnchor constraintEqualToAnchor:button.bottomAnchor constant:8.0],
        [panel.widthAnchor constraintEqualToConstant:240.0],
        [stack.leadingAnchor constraintEqualToAnchor:panel.leadingAnchor constant:12.0],
        [stack.trailingAnchor constraintEqualToAnchor:panel.trailingAnchor constant:-12.0],
        [stack.topAnchor constraintEqualToAnchor:panel.topAnchor constant:12.0],
        [stack.bottomAnchor constraintEqualToAnchor:panel.bottomAnchor constant:-12.0]
    ]];
    [self refresh];
    // Do not call makeKeyAndVisible: Telegram retains keyboard and focus.
    self.overlay.hidden = NO;
}

- (void)openMenu:(UIButton *)sender {
    self.panel.hidden = !self.panel.hidden;
    [self refresh];
    os_log(OS_LOG_DEFAULT, "RuslanGram Lab: button tapped");
}
- (void)toggleDemo:(UIButton *)sender {
    [NSUserDefaults.standardUserDefaults setBool:!RGEnabled() forKey:RGSettingKey];
    [self refresh];
}
- (void)closeMenu:(UIButton *)sender {
    self.panel.hidden = YES;
}
@end

static void RGScheduleMenu(void) {
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(2 * NSEC_PER_SEC)),
                   dispatch_get_main_queue(), ^{ [[RGLabController shared] installMenu]; });
}

__attribute__((constructor))
static void RGInitialize(void) {
    os_log(OS_LOG_DEFAULT, "RuslanGram dylib: Lab overlay loaded");
    dispatch_async(dispatch_get_main_queue(), ^{
        [NSNotificationCenter.defaultCenter addObserverForName:UIApplicationDidBecomeActiveNotification
            object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) {
                RGScheduleMenu();
            }];
        [NSNotificationCenter.defaultCenter addObserverForName:UIWindowDidBecomeKeyNotification
            object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) {
                if (![note.object isKindOfClass:RGLabWindow.class]) RGScheduleMenu();
            }];
        RGScheduleMenu();
    });
}
