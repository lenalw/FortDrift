# UML class diagram

The game follows the MVC pattern: the **model** holds the state and the rules, the **view** only reads
the model to draw it, and the **controller** turns the keys into calls to the model.
There is one diagram per part so they stay readable, then a last one showing how the 3 parts are linked.

Legend: `<|--` inheritance, `*--` composition (the owner creates and keeps the object),
`o--` aggregation (the object is kept but can exist without the owner), `-->` association (attribute),
`..>` dependency (only used as a parameter or created on the fly). Abstract classes are marked `<<abstract>>`.

## Model

```mermaid
classDiagram
    direction TB

    class GameModel {
        +state: str
        +circuit: Circuit
        +race: Race
        +cars: list~Car~
        +players: list~Player~
        +track_objects: list~TrackObject~
        +circuit_names: list~str~
        +circuit_index: int
        +nb_laps: int
        +car_catalogue: dict
        +race_frames: int
        +lap_end_frames: list
        +countdown_frames: int
        +rules_seen: bool
        +load_circuit(name)
        +spawn_cars()
        +update()
        +start_countdown()
        +update_countdown()
        +get_countdown_number() int
        +update_items()
        +use_item(player)
        +drop_trap(player, trap)
        +filter_input(player, player_input) dict
        +respawn_player(player)
        +get_terrain_at(x, y) Terrain
        +change_circuit(direction)
        +change_laps(direction)
        +change_car_type(player_index, direction)
        +change_car_color(player_index, direction)
        +reset_players()
    }

    class Player {
        +name: str
        +default_name: str
        +type_index: int
        +color_index: int
        +get_design(catalogue) str
        +add_letter(letter)
        +remove_letter()
        +fix_empty_name()
        +change_type(direction, catalogue)
        +change_color(direction, catalogue)
        +reset_choices()
    }

    class Circuit {
        +grid: list
        +rows: int
        +cols: int
        +nb_checkpoints: int
        +from_file(path)$ Circuit
        +group_checkpoints()
        +find_block(block) RoadTile
        +get_tile(col, row) RoadTile
        +get_tile_at_pixel(px, py) RoadTile
    }

    class RoadTile {
        +col: int
        +row: int
        +terrain: str
        +block: Block
    }

    class Race {
        +nb_checkpoints: int
        +total_laps: int
        +laps: list~int~
        +checkpoints_passed: list~set~
        +winner: int
        +respawn_points: list
        +blocked_actions: list~set~
        +items: list~Item~
        +traps_left: list~int~
        +enter_tile(player, car, tile)
        +validate_checkpoint(player, checkpoint_id, tile)
        +cross_finish(player)
        +respawn(player, car)
        +block_actions(player, actions)
        +clear_effects(player)
        +is_blocked(player, action) bool
        +give_random_item(player)
        +take_item(player) Item
        +use_trap(player) bool
        +is_finished() bool
    }

    class Car {
        +display_name: str$
        +acceleration: float$
        +turn_speed: float$
        +brake_force: float$
        +grip: float$
        +mass: float$
        +design: str
        +x: float
        +y: float
        +vx: float
        +vy: float
        +angle: float
        +terrain: Terrain
        +is_drifting: bool
        +slip: float
        +is_braking: bool
        +health: float
        +invincible_frames: int
        +speed: float
        +get_forward_vector() tuple
        +get_forward_speed() float
        +get_sideways_speed() float
        +set_velocity(forward, sideways)
        +accelerate()
        +reverse()
        +brake()
        +turn(direction)
        +update(terrain_at)
        +move(terrain_at)
        +collide_with(other, terrain_at)
        +push(dx, dy, terrain_at)
        +take_damage(amount)
        +hit_wall(speed)
        +repair()
        +is_invincible() bool
        +get_max_speed() float
    }
    class Speedster
    class Handler
    class Drifter
    class Heavy
    Car <|-- Speedster
    Car <|-- Handler
    Car <|-- Drifter
    Car <|-- Heavy

    class Terrain {
        <<abstract>>
        +respawns_car: bool$
        +is_solid: bool$
        +fall_damage: float$
        +traction: float
        +drift_threshold: float
        +drift_friction: float
        +ground_friction: float
        +get_name()* str
    }
    class Road
    class Grass
    class Dirt
    class Ice
    class Void
    class Water
    class Wall
    class Tree
    Terrain <|-- Road
    Terrain <|-- Grass
    Terrain <|-- Dirt
    Terrain <|-- Ice
    Terrain <|-- Void
    Void <|-- Water
    Terrain <|-- Wall
    Wall <|-- Tree

    class Block {
        <<abstract>>
        +get_name()* str
        +on_car_enter(player, car, tile, race)*
    }
    class Checkpoint {
        +checkpoint_id: int
    }
    class Finish
    class Boost
    class Start {
        +player_number: int
    }
    class SpecialBlock {
        +blocked: set~str~$
    }
    class SteeringLock
    class BrakeLock
    class EngineOff
    class Reset
    class Barrel {
        +damage: int$
        +speed_kept: float$
    }
    class Oil {
        +slide: float$
    }
    class Repair
    class ItemBlock
    Block <|-- Checkpoint
    Block <|-- Finish
    Block <|-- Boost
    Block <|-- Start
    Block <|-- SpecialBlock
    SpecialBlock <|-- SteeringLock
    SpecialBlock <|-- BrakeLock
    SpecialBlock <|-- EngineOff
    Block <|-- Reset
    Block <|-- Barrel
    Block <|-- Oil
    Block <|-- Repair
    Block <|-- ItemBlock

    class Item {
        <<abstract>>
        +rarity: str$
        +get_name()* str
        +use(player, game)*
    }
    class Mushroom
    class Banana
    class BombItem
    class Star
    class BlueShell
    Item <|-- Mushroom
    Item <|-- Banana
    Item <|-- BombItem
    Item <|-- Star
    Item <|-- BlueShell

    class TrackObject {
        <<abstract>>
        +x: float
        +y: float
        +is_done: bool
        +get_name()* str
        +update(cars)*
        +distance_to(car) float
    }
    class BananaPeel
    class Bomb {
        +timer: int
        +explosion_timer: int
        +is_exploding() bool
        +explode(cars)
    }
    class OilSlick
    TrackObject <|-- BananaPeel
    TrackObject <|-- Bomb
    TrackObject <|-- OilSlick

    GameModel *-- "2" Player
    GameModel *-- "0..1" Circuit
    GameModel *-- "0..1" Race
    GameModel *-- "2" Car
    GameModel o-- "*" TrackObject
    GameModel ..> Terrain : get_terrain_at
    Circuit *-- "*" RoadTile
    RoadTile o-- "0..1" Block
    Race o-- "0..2" Item
    Car --> "1" Terrain : terrain under the car
    Block ..> Race : on_car_enter
    Block ..> Car : on_car_enter
    Item ..> TrackObject : drops
    TrackObject ..> Car : update
```

## View

```mermaid
classDiagram
    direction TB

    class GameView {
        +screen: Surface
        +assets: AssetManager
        +circuit_renderer: CircuitRenderer
        +themes: list~Theme~
        +theme_index: int
        +cars: list~CarSprite~
        +hud: Hud
        +skid_marks: SkidMarks
        +track_surface: Surface
        +car_focus: int
        +quit_yes: bool
        +rules_page: int
        +rules_back_to: str
        +muted: bool
        +draw(model)
        +set_theme(theme)
        +change_theme(direction)
        +set_cars(cars)
        +move_car_focus(direction) bool
        +get_focused_row() tuple
        +reset_car_focus()
        +toggle_quit_choice()
        +reset_quit_choice()
        +move_rules_page(direction) bool
        +reset_rules_page(back_to)
        +toggle_mute()
        -_draw_menu(model)
        -_draw_racing(model)
        -_draw_rules(model)
        -_draw_finished(model)
        -_draw_keyboard(keys, center_x, top)
    }

    class AssetManager {
        +elements: dict
        +get(name) Surface
    }

    class CircuitRenderer {
        +theme: Theme
        +block_images: dict
        +checkpoint_flag: Surface
        +background: Surface
        +draw(screen, circuit)
        +draw_terrain(screen, terrain, x, y, random_image)
        -_build_background(circuit)
        -_draw_block(screen, block, x, y, horizontal, flag_start, flag_end)
        -_draw_checkpoint(screen, x, y, horizontal, flag_start, flag_end)
        -_draw_checkerboard(screen, x, y)
        -_is_checkpoint(circuit, col, row) bool
    }

    class Theme {
        <<abstract>>
        +name: str
        +get_tile_image(terrain) Surface
        +get_random_tile_image(terrain) Surface
        +get_object_image(terrain) Surface
        +draw_decor(screen, circuit)*
    }
    class ForestTheme
    class CityTheme
    class DesertTheme
    Theme <|-- ForestTheme
    Theme <|-- CityTheme
    Theme <|-- DesertTheme

    class CarSprite {
        +car: Car
        +image: Surface
        +draw(screen)
    }

    class Hud {
        +icons: dict
        +draw(screen, cars, player_names, race, race_frames)
    }

    class SkidMarks {
        +layer: Surface
        +segments: list
        +last_wheels: dict
        +clear()
        +update(cars)
        +draw(screen)
        +get_rear_wheels(car)$ list
    }

    GameView *-- "1" AssetManager
    GameView *-- "1" CircuitRenderer
    GameView *-- "3" Theme
    GameView *-- "2" CarSprite
    GameView *-- "1" Hud
    GameView *-- "1" SkidMarks
    CircuitRenderer o-- "0..1" Theme
    CircuitRenderer --> AssetManager
    Theme --> AssetManager
    CarSprite --> AssetManager
    Hud --> AssetManager
```

## Controller

```mermaid
classDiagram
    direction TB

    class GameController {
        +screen: Surface
        +clock: Clock
        +model: GameModel
        +view: GameView
        +input_handlers: list~InputHandler~
        +running: bool
        +get_window_size()$ tuple
        +run()
        +handle_events()
        +handle_keydown(event)
        +handle_menu_key(key)
        +handle_theme_key(key)
        +handle_circuit_key(key)
        +handle_car_key(event)
        +handle_rules_key(key)
        +handle_racing_key(key)
        +handle_pause_key(key)
        +handle_finished_key(key)
        +open_rules()
        +close_rules()
        +start_race()
        +update()
        +apply_input(car, player_input)
        +render()
        +quit()
    }

    class InputHandler {
        +mapping: dict
        +get_inputs() dict
    }

    GameController *-- "2" InputHandler
```

## How the 3 parts are linked

```mermaid
classDiagram
    direction LR
    class GameController
    class GameModel
    class GameView
    class InputHandler
    class Car
    class Race
    class CarSprite
    class Hud
    class SkidMarks

    GameController *-- GameModel : updates
    GameController *-- GameView : asks to draw
    GameController *-- "2" InputHandler : reads the keys
    GameController ..> Car : apply_input
    GameView ..> GameModel : reads
    CarSprite --> Car : draws
    Hud ..> Car : reads
    Hud ..> Race : reads
    SkidMarks ..> Car : reads
```
