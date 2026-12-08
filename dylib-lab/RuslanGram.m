#import <UIKit/UIKit.h>
#import <os/log.h>

static NSString *const RGSettingKey = @"RuslanGramLab.demoEnabled";
static NSInteger const RGButtonTag = 0x52474C42;

static UIWindow *RGActiveWindow(void) {
    UIApplication *app = UIApplication.sharedApplication;
    if (app.applicationState != UIApplicationStateActive) return nil;
    for (UIScene *scene in app.connectedScenes) {
        if (![scene isKindOfClass:UIWindowScene.class] ||
            scene.activationState != UISceneActivationStateForegroundActive) continue;
        for (UIWindow *window in ((UIWindowScene *)scene).windows) {
            if (window.isKeyWindow && window.rootViewController) return window;
        }
    }
    return nil;
}

static BOOL RGEnabled(void) {
    return [NSUserDefaults.standardUserDefaults boolForKey:RGSettingKey];
}

static void RGRefreshButton(UIButton *button) {
    [button setTitle:RGEnabled() ? @"LAB ON" : @"LAB" forState:UIControlStateNormal];
    button.backgroundColor = RGEnabled() ? UIColor.systemGreenColor : UIColor.systemBlueColor;
}

@interface RGLabController : NSObject
+ (instancetype)shared;
- (void)installMenu;
- (void)openMenu:(UIButton *)sender;
@end

@implementation RGLabController
+ (instancetype)shared {
    static RGLabController *instance;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ instance = [RGLabController new]; });
    return instance;
}

- (void)installMenu {
    UIWindow *window = RGActiveWindow();
    if (!window) return;
    UIView *existing = [window viewWithTag:RGButtonTag];
    if ([existing isKindOfClass:UIButton.class]) {
        [window bringSubviewToFront:existing];
        return;
    }
    UIButton *button = [UIButton buttonWithType:UIButtonTypeSystem];
    button.tag = RGButtonTag;
    button.translatesAutoresizingMaskIntoConstraints = NO;
    button.layer.cornerRadius = 16.0;
    button.titleLabel.font = [UIFont boldSystemFontOfSize:12.0];
    [button setTitleColor:UIColor.whiteColor forState:UIControlStateNormal];
    button.accessibilityLabel = @"RuslanGram Lab settings";
    RGRefreshButton(button);
    [button addTarget:self action:@selector(openMenu:) forControlEvents:UIControlEventTouchUpInside];
    [window addSubview:button];
    [NSLayoutConstraint activateConstraints:@[
        [button.trailingAnchor constraintEqualToAnchor:window.safeAreaLayoutGuide.trailingAnchor constant:-12.0],
        [button.topAnchor constraintEqualToAnchor:window.safeAreaLayoutGuide.topAnchor constant:56.0],
        [button.widthAnchor constraintEqualToConstant:72.0],
        [button.heightAnchor constraintEqualToConstant:32.0]
    ]];
}

- (void)openMenu:(UIButton *)sender {
    UIWindow *window = sender.window;
    UIViewController *vc = window.rootViewController;
    if (!vc || !vc.viewIfLoaded.window) return;
    while (vc.presentedViewController) vc = vc.presentedViewController;
    if ([vc isKindOfClass:UIAlertController.class] || vc.isBeingDismissed) return;
    BOOL enabled = RGEnabled();
    UIAlertController *menu = [UIAlertController alertControllerWithTitle:@"RUSGRAM LAB"
        message:enabled ? @"Demo: ON. Setting stored locally." : @"Demo: OFF. Toggle to test the dylib."
        preferredStyle:UIAlertControllerStyleAlert];
    [menu addAction:[UIAlertAction actionWithTitle:enabled ? @"Disable demo" : @"Enable demo"
        style:UIAlertActionStyleDefault handler:^(UIAlertAction *action) {
            [NSUserDefaults.standardUserDefaults setBool:!enabled forKey:RGSettingKey];
            RGRefreshButton(sender);
        }]];
    [menu addAction:[UIAlertAction actionWithTitle:@"Close" style:UIAlertActionStyleCancel handler:nil]];
    [vc presentViewController:menu animated:YES completion:nil];
}
@end

static void RGScheduleMenu(void) {
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(2 * NSEC_PER_SEC)),
                   dispatch_get_main_queue(), ^{ [[RGLabController shared] installMenu]; });
}

__attribute__((constructor))
static void RGInitialize(void) {
    os_log(OS_LOG_DEFAULT, "RuslanGram dylib: Lab menu loaded");
    dispatch_async(dispatch_get_main_queue(), ^{
        [NSNotificationCenter.defaultCenter addObserverForName:UIApplicationDidBecomeActiveNotification
            object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) {
                RGScheduleMenu();
            }];
        [NSNotificationCenter.defaultCenter addObserverForName:UIWindowDidBecomeKeyNotification
            object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) {
                RGScheduleMenu();
            }];
        RGScheduleMenu();
    });
}
