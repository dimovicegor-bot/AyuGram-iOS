#import "RGLabPreferences.h"

static NSString *const RGDemoKey = @"RuslanGramLab.demoEnabled";
static NSString *const RGHapticsKey = @"RuslanGramLab.hapticsEnabled";
static NSString *const RGAccentKey = @"RuslanGramLab.accent";
static NSString *const RGSearchKey = @"RuslanGramLab.searchEngine";

@implementation RGLabPreferences {
    NSUserDefaults *_defaults;
}
- (instancetype)initWithDefaults:(NSUserDefaults *)defaults {
    self = [super init];
    if (self) {
        _defaults = defaults;
        [_defaults registerDefaults:@{RGDemoKey: @NO, RGHapticsKey: @YES, RGAccentKey: @0, RGSearchKey: @0}];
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
+ (NSArray<NSString *> *)searchEngineNames {
    return @[@"Google", @"DuckDuckGo", @"Bing", @"Яндекс", @"Brave"];
}
- (NSInteger)searchEngine {
    NSInteger value = [_defaults integerForKey:RGSearchKey];
    return value >= 0 && value < (NSInteger)[RGLabPreferences searchEngineNames].count ? value : 0;
}
- (void)setSearchEngine:(NSInteger)value {
    [_defaults setInteger:(value >= 0 && value < (NSInteger)[RGLabPreferences searchEngineNames].count ? value : 0) forKey:RGSearchKey];
}
- (NSURL *)searchURLForQuery:(NSString *)query {
    NSString *clean = [query stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (!clean.length || clean.length > 2000) return nil;
    NSArray<NSString *> *bases = @[@"https://www.google.com/search", @"https://duckduckgo.com/", @"https://www.bing.com/search", @"https://yandex.com/search/", @"https://search.brave.com/search"];
    NSInteger engine = self.searchEngine;
    NSURLComponents *parts = [NSURLComponents componentsWithString:bases[engine]];
    parts.queryItems = @[[NSURLQueryItem queryItemWithName:engine == 3 ? @"text" : @"q" value:clean]];
    return parts.URL;
}
- (void)reset {
    for (NSString *key in @[RGDemoKey, RGHapticsKey, RGAccentKey, RGSearchKey]) {
        [_defaults removeObjectForKey:key];
    }
}
@end
