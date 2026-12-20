// Keeps its bottom edge above the on-screen keyboard.
//
// Why not KeyboardAvoidingView: it measures itself relative to its parent, so under our
// custom header it under-estimates the overlap and the composer ends up half hidden.
//
// Coordinate gotcha (measured on Android 17 in Expo Go): the keyboard's `screenY` is in
// full-screen coordinates, but `measureInWindow` is relative to the app's root view, which
// can start below the status bar. Comparing them directly was off by the status-bar height.
// So we compare distances from the BOTTOM of the screen instead, which both frames share:
//   keyboard reaches up   = screenHeight - keyboard.screenY
//   view bottom sits at   = rootHeight - (view.y + view.height)   (root fills to the bottom)
//   padding needed        = keyboard reach - view distance from bottom

import { useCallback, useEffect, useRef, useState, type ComponentRef, type ReactNode } from 'react';
import { Dimensions, Keyboard, Platform, View, type LayoutChangeEvent, type StyleProp, type ViewStyle } from 'react-native';

let rootHeight: number | null = null;

/** Root layout calls this with the height of the app's root view. */
export function onRootLayout(e: LayoutChangeEvent) {
  rootHeight = e.nativeEvent.layout.height;
}

export function KeyboardSafeView({ children, style }: { children: ReactNode; style?: StyleProp<ViewStyle> }) {
  const ref = useRef<ComponentRef<typeof View>>(null);
  const keyboardReach = useRef<number | null>(null); // keyboard height measured from the screen bottom
  const [padding, setPadding] = useState(0);

  const recompute = useCallback(() => {
    const reach = keyboardReach.current;
    if (reach == null) {
      setPadding(0);
      return;
    }
    ref.current?.measureInWindow((_x, y, _w, height) => {
      const frameHeight = rootHeight ?? Dimensions.get('screen').height;
      const viewGapToBottom = Math.max(0, frameHeight - (y + height));
      setPadding(Math.max(0, Math.round(reach - viewGapToBottom)));
    });
  }, []);

  useEffect(() => {
    const showEvent = Platform.OS === 'ios' ? 'keyboardWillShow' : 'keyboardDidShow';
    const hideEvent = Platform.OS === 'ios' ? 'keyboardWillHide' : 'keyboardDidHide';
    const show = Keyboard.addListener(showEvent, (e) => {
      // Includes the gesture/navigation bar under the keyboard.
      keyboardReach.current = Dimensions.get('screen').height - e.endCoordinates.screenY;
      recompute();
    });
    const hide = Keyboard.addListener(hideEvent, () => {
      keyboardReach.current = null;
      setPadding(0);
    });
    return () => {
      show.remove();
      hide.remove();
    };
  }, [recompute]);

  // The view's own size can change while the keyboard is open (e.g. the tab bar hides), so re-measure.
  return (
    <View ref={ref} onLayout={recompute} style={[{ flex: 1, paddingBottom: padding }, style]}>
      {children}
    </View>
  );
}
