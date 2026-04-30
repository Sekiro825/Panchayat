# 🎨 PANCHAYAT — Style Guide & Design System

**Version:** 1.0  
**Platform:** React Native + Expo (iOS/Android/Web)  
**Last Updated:** April 2026

---

## TABLE OF CONTENTS

1. Design Philosophy
2. Color System
3. Typography
4. Spacing & Layout Grid
5. Components Library
6. Interaction Patterns
7. Voice & Tone
8. Accessibility Standards
9. Platform-Specific Guidelines
10. Implementation Examples

---

## 1. DESIGN PHILOSOPHY

### Core Principles

**Trust Over Hype**
Panchayat is not Instagram. Residents use it to solve problems. Design must communicate reliability, accuracy, and transparency. Every button should be clear about what it does. Every error message should explain what went wrong and how to fix it.

**Voice-First, Not Voice-Only**
While voice is a primary input method (for 50+ age group), the interface must work equally well for typing. Text and voice are parallel paths to the same destination.

**Hierarchy Matters**
In a housing society, some information is urgent (emergencies, overdue complaints) and some is routine (vendor recommendations, event notices). Visual hierarchy must reflect this. Red = urgent. Gray = archived.

**Accessibility Is Not a Feature**
It's a requirement. A 65-year-old with bifocals and shaky hands must be able to use Panchayat as easily as a 32-year-old developer.

**Offline-First Mindset**
Many residents may have intermittent internet. The app should load cached data instantly. Sync happens in the background. Never show a loading spinner for more than 2 seconds.

---

## 2. COLOR SYSTEM

### Primary Palette

```
BRAND PRIMARY:  #2E7D32  (Panchayat Green)
  RGB: 46, 125, 50
  HSL: 123°, 46%, 34%
  Usage: Buttons, navigation bars, active states, success messages
  Psychology: Growth, trust, community

BRAND ACCENT:   #FFB300  (Warm Gold)
  RGB: 255, 179, 0
  HSL: 41°, 100%, 50%
  Usage: Important highlights, CTAs that need attention, vendor badges
  Psychology: Warmth, attention, trustworthiness (like street lights)

ALERT RED:      #D32F2F  (Emergency Red)
  RGB: 211, 47, 47
  HSL: 0°, 75%, 51%
  Usage: Emergency notices, overdue badges, critical errors
  Psychology: Urgency, action needed NOW

CALM BLUE:      #1976D2  (Information Blue)
  RGB: 25, 118, 210
  HSL: 213°, 79%, 46%
  Usage: Links, info icons, non-critical notifications
  Psychology: Information, calm focus
```

### Neutral Palette

```
PURE WHITE:     #FFFFFF  (RGB 255, 255, 255)
  Backgrounds, cards, input fields

LIGHT GRAY:     #F5F5F5  (RGB 245, 245, 245)
  Secondary backgrounds, disabled states, archived items

MEDIUM GRAY:    #BDBDBD  (RGB 189, 189, 189)
  Borders, dividers, secondary icons

DARK GRAY:      #424242  (RGB 66, 66, 66)
  Secondary text, helper text, placeholder text

CHARCOAL:       #212121  (RGB 33, 33, 33)
  Primary text, headings

PURE BLACK:     #000000  (RGB 0, 0, 0)
  Use sparingly. Prefer charcoal for text.
```

### Semantic Colors

```
SUCCESS:  #4CAF50 (Green)
  Complaint resolved, document indexed, resident approved

WARNING:  #FFC107 (Amber)
  Maintenance due soon, complaint overdue, low battery

ERROR:    #F44336 (Red)
  Failed upload, network error, invalid OTP

INFO:     #2196F3 (Light Blue)
  New notice, vendor called, event reminder
```

### Color Contrast (WCAG AAA)

All text must have a contrast ratio of at least 4.5:1 for normal text, 3:1 for large text.

```
✅ VALID:    Dark gray (#424242) text on white background = 9.2:1
✅ VALID:    White text on brand green (#2E7D32) = 5.1:1
❌ INVALID:  Light gray (#BDBDBD) text on white = 2.1:1 (too low)
❌ INVALID:  White on accent gold (#FFB300) = 1.1:1 (unusable)
```

### Interactive Element States

```
BUTTON: "Raise Complaint"

Default:
  Background: #2E7D32 (brand green)
  Text: white
  Border: none
  Shadow: 0px 2px 8px rgba(0,0,0,0.12)

Pressed:
  Background: #1B5E20 (darker green, -20% lightness)
  Shadow: 0px 4px 12px rgba(0,0,0,0.16)
  Animation: 100ms ease-in-out

Disabled:
  Background: #BDBDBD (medium gray)
  Text: #FFFFFF (white, but less contrast — signal: not interactive)
  Opacity: 60%

Hover (Web only):
  Background: #388E3C (lighter than default)
  Cursor: pointer
```

---

## 3. TYPOGRAPHY

### Font Family

**Primary Font: Inter**
- Open-source, highly legible at small sizes
- Perfect for app UI (not serif-y, not rounded)
- Free via Google Fonts
- Install: `expo install expo-font && npx expo prebuild`

```javascript
import { useFonts } from 'expo-font';

const [fontsLoaded] = useFonts({
  'inter-light': require('./fonts/Inter-Light.otf'),
  'inter-regular': require('./fonts/Inter-Regular.otf'),
  'inter-medium': require('./fonts/Inter-Medium.otf'),
  'inter-semibold': require('./fonts/Inter-SemiBold.otf'),
  'inter-bold': require('./fonts/Inter-Bold.otf'),
});
```

### Font Sizes & Line Heights

```
H1 (Page Title)
  Font Size:    32px
  Line Height:  1.2
  Font Weight:  700 (bold)
  Letter Spacing: -0.5px
  Usage: "Complaints", "Notices", main section headers
  Example: Notice board title

H2 (Section Header)
  Font Size:    24px
  Line Height:  1.3
  Font Weight:  600 (semibold)
  Letter Spacing: -0.2px
  Usage: Card titles, major subsections
  Example: "Active Complaints (3)", "Vendor Directory"

H3 (Subsection Header)
  Font Size:    18px
  Line Height:  1.4
  Font Weight:  600 (semibold)
  Usage: Notice titles, event names, complaint category
  Example: "Water Leakage - Flat 302"

Body Large
  Font Size:    16px
  Line Height:  1.5
  Font Weight:  400 (regular)
  Usage: Primary body text, long-form content
  Example: Complaint description, notice body text

Body Regular (Default)
  Font Size:    14px
  Line Height:  1.5
  Font Weight:  400 (regular)
  Usage: Default text throughout app
  Example: Resident names, vendor categories, notice summaries

Body Small
  Font Size:    12px
  Line Height:  1.4
  Font Weight:  400 (regular)
  Color: #424242 (dark gray, secondary text)
  Usage: Helper text, timestamps, metadata
  Example: "Posted by Vijay Patil on March 15"

Label
  Font Size:    12px
  Line Height:  1.2
  Font Weight:  600 (semibold)
  Text Transform: uppercase (optional)
  Letter Spacing: 0.5px
  Usage: Button text, form labels, badges
  Example: "EMERGENCY", "APR 15, 2024"

Button Text
  Font Size:    14px
  Line Height:  1.4
  Font Weight:  600 (semibold)
  Letter Spacing: 0.1px
  Usage: All buttons
  Example: "Raise Complaint", "View Details"
```

### Text Styling Rules

```
HEADINGS (H1, H2, H3):
  Always use brand primary color (#2E7D32) or charcoal (#212121)
  Never justify. Always left-align or center.
  Avoid hyphenation.

BODY TEXT:
  Default color: charcoal (#212121)
  Never use pure black unless you need maximum emphasis.
  Line length: max 80 characters on mobile (happens naturally)
              max 100 characters on desktop

SECONDARY TEXT (helper, timestamps):
  Color: dark gray (#424242)
  Always smaller than body text (12px max)
  Avoid color contrast below 4.5:1

EMPHASISED TEXT:
  Bold (font-weight 600+): Important info that must be noticed
  Italic: Rarely used. Avoid if possible.
  Underline: Only for links. Never use for emphasis.

LINKS:
  Color: calm blue (#1976D2)
  Underline: Only on web. Remove on mobile (tap target is enough).
  On press: Darken to #1565C0

ERROR TEXT:
  Color: alert red (#D32F2F)
  Font weight: 500 (medium)
  Must always include an icon or visual indicator too (red icon)
```

---

## 4. SPACING & LAYOUT GRID

### Base Unit: 8px

Every spacing value is a multiple of 8px. This creates rhythm and consistency.

```
SPACING SCALE:
  4px    = 0.5x (half spacing, use sparingly)
  8px    = 1x   (base unit)
  12px   = 1.5x (avoid if possible, prefer 16px)
  16px   = 2x   (common: padding inside cards, gaps between elements)
  24px   = 3x   (common: section spacing)
  32px   = 4x   (large section spacing, page margins)
  40px   = 5x   (rarely used)
  48px   = 6x   (rarely used)

MARGINS:
  Page margins (left/right):     16px on mobile
                                32px on tablet
                                48px on desktop

  Section spacing (top/bottom):  24px between major sections

PADDING:
  Card padding:                  16px
  Button padding:                12px vertical, 16px horizontal
  Input field padding:           12px
  List item padding:             12px (vertical), 16px (horizontal)

GAPS:
  Between list items:            8px (or 0px for borderless list)
  Between form fields:           16px
  Between action buttons:        12px (horizontal)
```

### Layout Grid (Mobile-First)

```
MOBILE (< 600px):
  Columns: 4
  Gutter: 16px
  Margin: 16px
  Width per column: (screen - 32px) / 4 - gutter

TABLET (600px – 1024px):
  Columns: 8
  Gutter: 24px
  Margin: 24px
  Width per column: (screen - 48px) / 8 - gutter

DESKTOP (> 1024px):
  Columns: 12
  Gutter: 24px
  Margin: 48px
  Width per column: (screen - 96px) / 12 - gutter

Example:
  Mobile:  [16px margin] [4-col grid] [16px margin]
  Tablet:  [24px margin] [8-col grid] [24px margin]
  Desktop: [48px margin] [12-col grid] [48px margin]
```

### Safe Areas (iOS Notch, Android)

Always respect safe areas:

```javascript
import { useSafeAreaInsets } from 'react-native-safe-area-context';

const App = () => {
  const insets = useSafeAreaInsets();
  
  return (
    <ScrollView contentInsetAdjustmentBehavior="automatic">
      <View style={{ paddingTop: insets.top }}>
        {/* Content */}
      </View>
    </ScrollView>
  );
};
```

---

## 5. COMPONENTS LIBRARY

### 5.1 Button

```javascript
// Button component
<Button
  title="Raise Complaint"
  onPress={() => navigation.navigate('ComplaintForm')}
  variant="primary"  // primary | secondary | tertiary | danger
  size="large"       // small | medium | large
  disabled={false}
  icon="plus"        // optional
/>

// Variants:
// primary (solid green): Main action buttons
// secondary (outline green): Alternative actions
// tertiary (text only): Less important actions
// danger (solid red): Destructive actions (delete, close)

// Sizes:
// small: 40px height, 12px font
// medium: 48px height, 14px font (default)
// large: 56px height, 16px font

// Styling:
primary: {
  backgroundColor: '#2E7D32',
  color: white,
  borderRadius: 8px,
  paddingVertical: 12px,
  paddingHorizontal: 16px,
  minWidth: 120px,
}

secondary: {
  backgroundColor: white,
  color: '#2E7D32',
  borderWidth: 1,
  borderColor: '#2E7D32',
  borderRadius: 8px,
}
```

### 5.2 Input Field

```javascript
<TextInput
  placeholder="Enter society code (e.g., PALM42)"
  value={societyCode}
  onChangeText={setSocietyCode}
  placeholderTextColor="#BDBDBD"
  editable={!isLoading}
  maxLength={6}
/>

// Styling:
{
  fontSize: 16px,
  lineHeight: 24px,
  paddingVertical: 12px,
  paddingHorizontal: 16px,
  borderWidth: 1,
  borderColor: '#BDBDBD',
  borderRadius: 8px,
  backgroundColor: white,
}

// Focused state:
{
  borderColor: '#2E7D32',
  borderWidth: 2,
}

// Error state:
{
  borderColor: '#D32F2F',
}
```

### 5.3 Card

```javascript
<Card
  title="Water Leakage"
  subtitle="Flat 302"
  onPress={() => viewComplaint(complaintId)}
  showBadge={true}
  badgeText="OVERDUE"
  badgeColor="red"
>
  <Text>Description of the issue...</Text>
</Card>

// Styling:
{
  backgroundColor: white,
  borderRadius: 12px,
  marginHorizontal: 16px,
  marginVertical: 8px,
  paddingHorizontal: 16px,
  paddingVertical: 12px,
  shadowColor: '#000',
  shadowOffset: { width: 0, height: 2 },
  shadowOpacity: 0.12,
  shadowRadius: 8px,
  elevation: 4,  // Android
}

// Badge (top-right corner):
{
  backgroundColor: #D32F2F,  // for overdue
  color: white,
  paddingVertical: 4px,
  paddingHorizontal: 8px,
  borderRadius: 4px,
  fontSize: 10px,
  fontWeight: 600,
}
```

### 5.4 Badge

```javascript
<Badge
  text="EMERGENCY"
  variant="error"     // error | success | warning | info
  size="medium"       // small | medium | large
/>

// Variants:
error:     backgroundColor: '#D32F2F', color: white
success:   backgroundColor: '#4CAF50', color: white
warning:   backgroundColor: '#FFC107', color: charcoal
info:      backgroundColor: '#2196F3', color: white
neutral:   backgroundColor: '#BDBDBD', color: charcoal

// Sizes:
small:   fontSize: 10px, padding: 4px 8px
medium:  fontSize: 12px, padding: 6px 12px
large:   fontSize: 14px, padding: 8px 16px
```

### 5.5 Modal / Bottom Sheet

```javascript
// For complaints, vendor rating, urgent dialogs
<BottomSheet
  snapPoints={[200, 400, '100%']}
  isOpen={isOpen}
  onClose={handleClose}
>
  <View style={{ padding: 16px }}>
    {/* Content */}
  </View>
</BottomSheet>

// iOS: Slides from bottom, has drag handle
// Android: Similar behavior, respects system gestures
// Max height: 90% of screen (leave top space for dismissal)
```

### 5.6 List Items

```javascript
<ListItem
  title="Ramesh Plumbing"
  subtitle="4.5★ (23 reviews) • 98XXXXX"
  onPress={handleCall}
  rightIcon="phone"
  showDivider={true}
  badge="VERIFIED"
/>

// Styling:
{
  paddingVertical: 12px,
  paddingHorizontal: 16px,
  borderBottomWidth: 1,
  borderBottomColor: '#F5F5F5',
}

// Title: charcoal, 14px, medium weight
// Subtitle: dark gray, 12px, regular weight
// Icons: 24x24px, accent color, right-aligned
```

### 5.7 Notice/Alert Box

```javascript
<Alert
  type="emergency"    // emergency | info | warning | success
  title="Lift Maintenance Tomorrow"
  message="Lift will be shut from 9 AM to 5 PM"
  action={
    <Button title="Got it" variant="secondary" />
  }
/>

// Styling:
emergency: {
  backgroundColor: rgba(211, 47, 47, 0.08),   // light red
  borderLeftWidth: 4,
  borderLeftColor: '#D32F2F',
  padding: 16px,
  borderRadius: 8px,
}

info: {
  backgroundColor: rgba(25, 118, 210, 0.08),
  borderLeftWidth: 4,
  borderLeftColor: '#1976D2',
  padding: 16px,
  borderRadius: 8px,
}
```

### 5.8 Voice Recorder Widget

```javascript
<VoiceRecorder
  isRecording={isRecording}
  recordingDuration={duration}
  onRecordStart={handleStart}
  onRecordStop={handleStop}
  onRecordCancel={handleCancel}
  maxDuration={60}  // seconds
/>

// Visual States:
// 1. Ready (idle): Blue mic icon, text "Hold to record"
// 2. Recording: Red mic icon pulsing, timer counting up
// 3. Playing back: Green playback icon, waveform visualization
// 4. Submitted: Gray icon, text "Recording sent"

// Animation:
// Recording indicator: Scale pulse 1.0 → 1.1 → 1.0 (2s loop)
// Duration timer: Charcoal color, updates every second
```

### 5.9 Tab Navigation

```javascript
<TabNavigator
  tabs={[
    { label: "Home", icon: "home", screen: "HomeScreen" },
    { label: "Ask Bot", icon: "message", screen: "BotScreen" },
    { label: "Complaints", icon: "alert-circle", screen: "ComplaintsScreen" },
    { label: "Vendors", icon: "users", screen: "VendorsScreen" },
    { label: "More", icon: "menu", screen: "MoreScreen" },
  ]}
  activeTabColor="#2E7D32"
  inactiveTabColor="#BDBDBD"
/>

// Styling:
{
  height: 60px,
  backgroundColor: white,
  borderTopWidth: 1,
  borderTopColor: '#F5F5F5',
  paddingBottom: safeAreaInsets.bottom,
}

// Active tab: Icon green, label green
// Inactive tab: Icon gray, label gray
```

---

## 6. INTERACTION PATTERNS

### 6.1 Animations

**Duration Guidelines:**
- Micro interactions (button press): 100–150ms
- Screen transitions: 300–400ms
- Transitions (expand/collapse): 250–350ms
- Loading indicators: 1.2s loop (holds user attention without being distracting)

```javascript
import { Animated } from 'react-native';

// Button press feedback
const handlePress = () => {
  Animated.sequence([
    Animated.timing(scale, { toValue: 0.95, duration: 100 }),
    Animated.timing(scale, { toValue: 1.0, duration: 100 }),
  ]).start();
};

// Page transition (Expo Router handles this)
// Default: Slide from right (iOS), Fade (Android)

// Expand/collapse card
const [isExpanded, setIsExpanded] = useState(false);
const heightValue = new Animated.Value(0);

const toggleExpand = () => {
  Animated.timing(heightValue, {
    toValue: isExpanded ? 0 : 200,
    duration: 300,
    useNativeDriver: false,
  }).start();
  setIsExpanded(!isExpanded);
};

// Loading spinner
// Use Expo's ActivityIndicator:
<ActivityIndicator size="large" color="#2E7D32" />
// Never show for more than 2 seconds (timeout to error state)
```

### 6.2 Haptic Feedback

```javascript
import * as Haptics from 'expo-haptics';

// Light tap (button press)
Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);

// Medium tap (important action)
Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);

// Heavy/error (destructive action, error)
Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy);

// Notification (success, warning)
Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning);
```

**When to Use:**
- Button press: Light
- Form submission: Medium
- Error (invalid OTP): Heavy + error red color
- Complaint resolved: Success notification
- Complaint escalated (overdue): Warning notification

### 6.3 Bottom Sheet Interactions

```javascript
// Resident rates vendor after using them

<BottomSheet
  snapPoints={[300, 500]}
  enablePanDownToClose={true}
  handleIndicatorStyle={{ backgroundColor: '#BDBDBD' }}
>
  <View style={{ padding: 16px }}>
    <Text style={styles.h3}>How was Ramesh Plumbing?</Text>
    
    {/* Star rating */}
    <View style={{ marginVertical: 20px }}>
      {[1, 2, 3, 4, 5].map((star) => (
        <TouchableOpacity key={star} onPress={() => setRating(star)}>
          <Icon
            name={star <= rating ? "star-fill" : "star"}
            size={40}
            color={star <= rating ? "#FFB300" : "#BDBDBD"}
            style={{ marginHorizontal: 8px }}
          />
        </TouchableOpacity>
      ))}
    </View>

    {/* Text review */}
    <TextInput
      placeholder="What could be improved?"
      multiline
      numberOfLines={3}
      maxLength={200}
    />

    <Button title="Submit Rating" variant="primary" />
  </View>
</BottomSheet>
```

### 6.4 Pull-to-Refresh

```javascript
<FlatList
  data={notices}
  refreshControl={
    <RefreshControl
      refreshing={isRefreshing}
      onRefresh={handleRefresh}
      tintColor="#2E7D32"
    />
  }
/>

// On iOS: Gray spinner appears at top, pull down to refresh
// On Android: Material Design spinner, color = brand green
```

### 6.5 Gesture Swipe to Delete (Lists)

```javascript
// Swipe left to delete/archive in complaint list
<Swipeable
  renderRightActions={(progress, dragX) => (
    <DeleteAction onPress={handleDelete} />
  )}
>
  <ListItem complaint={complaint} />
</Swipeable>

// Red "Delete" button appears on right swipe
// Swipe back or tap elsewhere to cancel
```

---

## 7. VOICE & TONE

### Core Voice Characteristics

**Friendly but Professional**
Not corporate jargon, not teenage slang. Speak to a 55-year-old secretary and a 28-year-old IT professional the same way.

**Clear Over Clever**
No puns, no humor that requires cultural context. If it's not immediately clear, rewrite.

**Action-Oriented**
Every message should answer: What do I do next? Don't just say there's a problem. Say how to fix it.

### Examples

❌ **Bad:** "Oops! Looks like something went wrong."  
✅ **Good:** "We couldn't upload your photo. Check your internet connection and try again."

❌ **Bad:** "Your maintenance fees are outstanding."  
✅ **Good:** "Your maintenance fee of ₹5,000 is due by March 10. Pay now to avoid ₹500 late fee."

❌ **Bad:** "This document couldn't be indexed."  
✅ **Good:** "We're still reading your bye-laws. This usually takes 1-2 minutes. You'll get a notification when it's ready."

### Error Messages

Always include:
1. **What happened** (in plain terms)
2. **Why it happened** (if helpful)
3. **What to do next** (action steps)

```
❌ "Error 429"
✅ "You're asking too many questions too fast. Wait a minute, then try again."

❌ "Network timeout"
✅ "Our server didn't respond. Check your internet connection and try again."

❌ "PDF processing failed"
✅ "We couldn't read your file. Make sure it's a valid PDF (under 50 MB) and try uploading again."
```

### Success Messages

Keep them brief, positive, and action-oriented:

```
✅ "Complaint raised! Vijay Patil has been notified."
✅ "Your rating helped other residents find great vendors."
✅ "Notice posted. All residents have been notified."
```

### Empty States

Never show a blank screen. Always explain why it's empty and suggest what to do next:

```
❌ "No notices"
✅ "No notices yet. Your secretary will post updates here."

❌ "No complaints"
✅ "No active complaints. Raise one if you spot an issue."

❌ "No vendors"
✅ "Your committee hasn't added vendors yet. Suggest one: [+ button]"
```

---

## 8. ACCESSIBILITY STANDARDS (WCAG 2.1 AA)

### 8.1 Touch Targets

```
Minimum size:        44x44 px (iOS), 48x48 dp (Android)
Recommended spacing: 8px between adjacent targets
Exception:           Icons can be 24x24 if padding gives 44px tap area

Example:
Button text "Raise Complaint"
  Content: 14px font
  Padding: 12px vertical, 16px horizontal
  Resulting size: 38px high, 120px wide → ✅ Valid (44px tall)

Icon link to phone vendor
  Icon: 20x20 px
  Padding: 12px all around
  Resulting size: 44x44 px → ✅ Valid
```

### 8.2 Color Contrast

```
Normal text:  Minimum 4.5:1 contrast ratio
Large text:   Minimum 3:1 contrast ratio
UI elements:  Minimum 3:1 contrast ratio

Test with:
  https://webaim.org/resources/contrastchecker/

✅ Valid:     Charcoal (#212121) on white = 10.6:1
✅ Valid:     White on brand green (#2E7D32) = 5.1:1
❌ Invalid:   Dark gray (#424242) on medium gray (#BDBDBD) = 1.9:1
```

### 8.3 Text Sizing

```
Body text minimum:    14px
Minimum line height:  1.4
Not all caps:         Use title case or sentence case only

Good:      "Raise a Complaint"  "Water Leakage in Flat 302"
Bad:       "RAISE A COMPLAINT"  "WATER LEAKAGE IN FLAT 302"

Avoid:     Italic, underline, strikethrough (use color instead)
OK:        Bold for emphasis, but sparingly
```

### 8.4 Keyboard Navigation (Web/Tablet)

All interactive elements must be reachable via Tab key:
- Buttons, links: visible focus ring (2px border, brand color)
- Form inputs: outline on focus
- Modal: focus trapped within modal (Tab loops inside)
- Escape key: closes modal

```javascript
<TouchableOpacity
  accessible={true}
  accessibilityLabel="Raise Complaint Button"
  accessibilityHint="Opens form to report issues in your society"
>
  <Text>Raise Complaint</Text>
</TouchableOpacity>
```

### 8.5 Screen Reader Labels

```javascript
// For every interactive element, provide:
<TouchableOpacity
  accessible={true}
  accessibilityLabel="Star rating: 4 out of 5 stars"
  accessibilityHint="Rate your experience with this vendor"
>
  {/* stars */}
</TouchableOpacity>

// For lists:
<FlatList
  accessible={true}
  accessibilityLabel="List of active complaints"
  data={complaints}
  renderItem={({ item }) => (
    <View accessible={true} accessibilityLabel={`${item.category}: ${item.description}`}>
      {/* complaint */}
    </View>
  )}
/>

// Icons should have labels:
<Icon
  name="phone"
  accessibilityLabel="Call vendor"
  accessibilityRole="button"
/>
```

### 8.6 Avoid Flashing

- No animations/flashes more than 3 times per second
- No auto-playing videos
- No auto-playing audio

---

## 9. PLATFORM-SPECIFIC GUIDELINES

### 9.1 iOS

**Status Bar**
```javascript
import { StatusBar } from 'expo-status-bar';

<StatusBar barStyle="dark-content" />
// On dark screens: barStyle="light-content"
```

**Safe Area**
- Respect notch (Face ID) and dynamic island
- Expo Router handles this automatically

**Back Gesture**
- Users expect to swipe from left edge to go back
- Don't disable this (unless absolutely necessary)
- Provide explicit back button if gesture feels hidden

**App Switcher**
- Show the app in an active state (don't black out)
- Last viewed screen is restored (Expo Router does this)

### 9.2 Android

**Back Button**
- Physical back button should go back
- Swiping from back button side also goes back
- Implement onBackPress in each screen

```javascript
import { useEffect } from 'react';
import { BackHandler } from 'react-native';

export const ComplaintDetailsScreen = ({ navigation }) => {
  useEffect(() => {
    const backAction = () => {
      navigation.goBack();
      return true;
    };
    const backHandler = BackHandler.addEventListener(
      'hardwareBackPress',
      backAction
    );
    return () => backHandler.remove();
  }, [navigation]);
};
```

**Keyboard**
- Always ensure "Done" button on keyboard is visible
- Use keyboardType="default" for most fields
- Use keyboardType="phone-pad" for phone numbers

**Hardware Keys**
- Volume keys: Don't override (users expect volume control)
- Power button: Don't override

### 9.3 Web (Admin Panel)

**Responsive Breakpoints:**
- Mobile: < 600px (full width)
- Tablet: 600–1024px
- Desktop: > 1024px

**Keyboard Shortcuts** (desktop only)
```
Cmd/Ctrl + B     : Toggle sidebar
Cmd/Ctrl + /     : Focus search
Enter            : Submit form
Escape           : Close modal
Tab              : Navigate forward
Shift + Tab      : Navigate backward
```

**Mouse Hover States**
- Buttons: Change background color
- Links: Underline + color change
- Cards: Slight shadow lift
- Cursor: pointer on clickable elements

---

## 10. IMPLEMENTATION EXAMPLES

### 10.1 Bot Query Screen

```jsx
import React, { useState } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { FlashList } from '@shopify/flash-list';
import { VoiceRecorder } from '@/components/VoiceRecorder';
import { ChatBubble } from '@/components/ChatBubble';

export const BotScreen = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([
    { id: 1, role: 'bot', text: 'Hi! Ask me anything about your society rules.' }
  ]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSendQuery = async () => {
    if (!query.trim()) return;

    // Add user message
    setMessages(prev => [...prev, { 
      id: Date.now(), 
      role: 'user', 
      text: query 
    }]);
    setQuery('');
    setIsLoading(true);

    try {
      const response = await api.post('/bot/query', { query });
      
      // Add bot response
      setMessages(prev => [...prev, {
        id: Date.now(),
        role: 'bot',
        text: response.response,
        sources: response.sources,
        confidence: response.confidence
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: Date.now(),
        role: 'bot',
        text: 'I couldn\'t fetch an answer. Please try again.',
        isError: true
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleVoiceRecorded = async (uri) => {
    setIsLoading(true);
    try {
      const transcribed = await api.post('/bot/voice-query', { audio: uri });
      setQuery(transcribed.text); // Pre-fill query
      await handleSendQuery();
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      {/* Chat messages */}
      <FlashList
        data={messages}
        renderItem={({ item }) => (
          <ChatBubble
            message={item.text}
            isFromBot={item.role === 'bot'}
            sources={item.sources}
            isError={item.isError}
          />
        )}
        keyExtractor={item => item.id.toString()}
        estimatedItemSize={100}
        contentContainerStyle={styles.messageList}
      />

      {/* Loading indicator */}
      {isLoading && <ActivityIndicator size="large" color="#2E7D32" />}

      {/* Input area */}
      <View style={styles.inputContainer}>
        <TextInput
          style={styles.input}
          placeholder="Ask about your society..."
          value={query}
          onChangeText={setQuery}
          editable={!isLoading}
          placeholderTextColor="#BDBDBD"
        />
        <Button
          onPress={handleSendQuery}
          disabled={!query.trim() || isLoading}
          icon="send"
        />
      </View>

      {/* Voice recorder */}
      <VoiceRecorder
        onRecordStop={handleVoiceRecorded}
        maxDuration={60}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  messageList: {
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  inputContainer: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderTopWidth: 1,
    borderTopColor: '#F5F5F5',
    gap: 8,
  },
  input: {
    flex: 1,
    fontSize: 14,
    paddingHorizontal: 12,
    paddingVertical: 12,
    borderWidth: 1,
    borderColor: '#BDBDBD',
    borderRadius: 8,
  },
});
```

### 10.2 Complaint Card

```jsx
import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Icon } from '@/components/Icon';
import { Badge } from '@/components/Badge';

export const ComplaintCard = ({ complaint, onPress }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'open':
        return '#FFB300'; // amber
      case 'assigned':
        return '#1976D2'; // blue
      case 'in_progress':
        return '#2196F3'; // light blue
      case 'resolved':
        return '#4CAF50'; // green
      default:
        return '#BDBDBD';
    }
  };

  const isOverdue = complaint.resolution_time_hours && complaint.resolution_time_hours > 48;

  return (
    <TouchableOpacity
      style={[
        styles.card,
        isOverdue && styles.cardOverdue
      ]}
      onPress={onPress}
    >
      <View style={styles.header}>
        <Text style={styles.title}>{complaint.category.toUpperCase()}</Text>
        {isOverdue && <Badge variant="error" text="OVERDUE" size="small" />}
      </View>

      <Text style={styles.description} numberOfLines={2}>
        {complaint.description}
      </Text>

      <View style={styles.footer}>
        <View style={styles.statusBadge}>
          <View
            style={[
              styles.statusDot,
              { backgroundColor: getStatusColor(complaint.status) }
            ]}
          />
          <Text style={styles.statusText}>{complaint.status}</Text>
        </View>

        <Text style={styles.timestamp}>
          {new Date(complaint.created_at).toLocaleDateString('en-IN')}
        </Text>
      </View>

      {/* Photos indicator */}
      {complaint.photo_urls && complaint.photo_urls.length > 0 && (
        <Icon
          name="image"
          size={16}
          color="#1976D2"
          style={styles.photoIndicator}
        />
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    marginHorizontal: 16,
    marginVertical: 8,
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderLeftWidth: 4,
    borderLeftColor: '#FFB300',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 2,
  },
  cardOverdue: {
    borderLeftColor: '#D32F2F',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  title: {
    fontSize: 14,
    fontWeight: '600',
    color: '#212121',
  },
  description: {
    fontSize: 14,
    lineHeight: 20,
    color: '#424242',
    marginBottom: 12,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
  },
  statusText: {
    fontSize: 12,
    fontWeight: '500',
    color: '#424242',
    textTransform: 'capitalize',
  },
  timestamp: {
    fontSize: 12,
    color: '#BDBDBD',
  },
  photoIndicator: {
    position: 'absolute',
    top: 12,
    right: 16,
  },
});
```

### 10.3 Secretary Admin Dashboard

```jsx
import React, { useEffect, useState } from 'react';
import { View, StyleSheet, ScrollView } from 'react-native';
import { BarChart } from 'react-native-chart-kit';
import { MetricCard } from '@/components/MetricCard';
import { api } from '@/services/api';

export const AdminDashboard = () => {
  const [analytics, setAnalytics] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const data = await api.get('/analytics/overview');
      setAnalytics(data);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) return <ActivityIndicator size="large" color="#2E7D32" />;

  return (
    <ScrollView style={styles.container}>
      {/* Key Metrics */}
      <View style={styles.metricsRow}>
        <MetricCard
          title="Active Residents"
          value={analytics.activeResidents}
          subtext={`${analytics.percentageParticipation}% participation`}
        />
        <MetricCard
          title="Open Complaints"
          value={analytics.openComplaints}
          subtext={`Avg: ${analytics.avgResolutionHours}h`}
          color="warning"
        />
      </View>

      <View style={styles.metricsRow}>
        <MetricCard
          title="Bot Queries"
          value={analytics.botQueries}
          subtext={`This month`}
        />
        <MetricCard
          title="Notice Read Rate"
          value={`${analytics.noticeReadRate}%`}
          subtext={`All residents`}
          color="success"
        />
      </View>

      {/* Bot Usage Chart */}
      <Text style={styles.sectionTitle}>Bot Queries This Month</Text>
      <BarChart
        data={{
          labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
          datasets: [{ data: analytics.botQueriesWeekly }]
        }}
        width={width - 32}
        height={220}
        chartConfig={{
          backgroundColor: '#FFFFFF',
          backgroundGradientFrom: '#FFFFFF',
          backgroundGradientTo: '#F5F5F5',
          color: (opacity = 1) => `rgba(46, 125, 50, ${opacity})`,
          labelColor: (opacity = 1) => `rgba(66, 66, 66, ${opacity})`,
        }}
      />

      {/* Top Questions */}
      <Text style={styles.sectionTitle}>Top 5 Questions Asked</Text>
      {analytics.topQuestions.map((q, idx) => (
        <View key={idx} style={styles.questionCard}>
          <Text style={styles.questionText}>{q.query}</Text>
          <Text style={styles.questionCount}>{q.count} times</Text>
        </View>
      ))}

      {/* Action Buttons */}
      <Button
        title="View All Analytics"
        variant="secondary"
        style={styles.fullWidthButton}
      />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
    paddingVertical: 16,
  },
  metricsRow: {
    flexDirection: 'row',
    gap: 16,
    paddingHorizontal: 16,
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#212121',
    paddingHorizontal: 16,
    marginBottom: 12,
  },
  questionCard: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 16,
    marginVertical: 6,
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 8,
    borderLeftWidth: 4,
    borderLeftColor: '#FFB300',
  },
  questionText: {
    fontSize: 14,
    fontWeight: '500',
    color: '#212121',
    marginBottom: 4,
  },
  questionCount: {
    fontSize: 12,
    color: '#BDBDBD',
  },
  fullWidthButton: {
    marginHorizontal: 16,
    marginTop: 24,
  },
});
```

---

## SUMMARY

This design system ensures:
- **Consistency** across all platforms (iOS, Android, Web)
- **Accessibility** for all residents (young and old, with or without disabilities)
- **Performance** (animations are smooth, no jank)
- **Cultural appropriateness** (respects Indian context, avoids Western assumptions)
- **Simplicity** (new developers can understand and extend the system)

**Golden Rule:** When in doubt, prioritize clarity over cleverness. A 65-year-old secretary must understand every button and every error message.
