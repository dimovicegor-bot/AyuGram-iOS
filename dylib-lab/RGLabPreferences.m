#import "RGLabPreferences.h"

static NSString *const RGDemoKey = @"RuslanGramLab.demoEnabled";
static NSString *const RGHapticsKey = @"RuslanGramLab.hapticsEnabled";
static NSString *const RGAccentKey = @"RuslanGramLab.accent";

@implementation RGLabPreferences {
    NSUserDefaults *_defaults;
}
- (instancetype)initWithDefaults:(NSUserDefaults *)defaults {
    self = [super init];
    if (self) {
        _defaults = defaults;
        [_defaults registerDefaults:@{RGDemoKey: @NO, RGHapticsKey: @YES, RGAccentKey: @0}];
    }
    return self;
}
- (BOOL)demoEnabled { return [_defaults boolForKey:RGDemoKey]; }
- (void)setDemoEnabled:(BOOL)value { [_defaults setBool:value forKey:RGDemoKey]; }
- (BOOL)hapticsEnabled { return [_defaults boolForKey:RGHapticsKey]; }
- (void)setHapticsEnabled:(BOOL)value { [_defaults setBool:value forKey:RGHapticsKey]; }
- (NSInteger)accent {
    NSInteger value = [_defaults integerForKey:RGAccentKey];
    return value >= 0 && value <= 2 ? value : 0;
}
- (void)setAccent:(NSInteger)value { [_defaults setInteger:(value >= 0 && value <= 2 ? value : 0) forKey:RGAccentKey]; }
- (void)reset {
    for (NSString *key in @[RGDemoKey, RGHapticsKey, RGAccentKey]) {
        [_defaults removeObjectForKey:key];
    }
}
@end
