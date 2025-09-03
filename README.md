# reflex --env prod style loss

Demonstrates how reflex losses the style of a wrapped react custom component
when running in prod mode.

To reproduce just run with `reflex run` and observer the rendered table. Then
run with `reflex run --env prod` and note how all the borders of the table
widget and its cells disappear.