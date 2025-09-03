"""Reflex custom component wrapping for Adazzle's react-data-grid."""

from typing import Any, Callable, Literal
from pydantic import computed_field
import reflex as rx
from reflex.components.props import PropsBase
from reflex.event import EventSpec
from reflex.vars import FunctionVar, FunctionStringVar

from reflex.utils.format import format_ref, to_camel_case


class GridAPI(rx.Base):
    id: str

    @computed_field
    @property
    def _api(self) -> rx.Var:
        # do not create if the id is dynamic or unspecified
        if self.id is None or isinstance(self.id, rx.Var):
            return None
        return f"refs['{format_ref(self.id)}']?.current"

    def __getattr__(self, name: str) -> Callable[..., EventSpec]:
        def _call_api(*args, **kwargs) -> EventSpec:
            """Call the GridAPI method with the given arguments.

            Args:
                *args: Arguments to pass to the API method.
                **kwargs: Keyword arguments to pass to rx.call_script.

            Returns:
                EventSpec: The event specification.
            """
            var_args = [str(rx.Var.create(arg)) for arg in args]
            return rx.call_script(
                f"{self._api}.{to_camel_case(name)}({', '.join(var_args)})",
                **kwargs,
            )

        return _call_api

    def select_cell(self, column_index: int, row_index: int) -> EventSpec:
        return self.selectCell({"idx": column_index, "rowIdx": row_index})


SortDirection = Literal["ASC", "DESC"]


def set_to_list(input_set: rx.Var[Any]) -> tuple[rx.Var[list]]:
    """Convert a set to a list so that it can be turned into json for transport"""
    return (FunctionStringVar("Array.from").call(input_set),)


def map_to_dict(input_map: Any) -> tuple[rx.Var[dict]]:
    """Convert a map to a dictionary so that it can be turned into json for transport"""
    return (FunctionStringVar("Object.fromEntries").call(input_map),)


def on_cell_double_click_handler(
    args: rx.Var[Any], event: rx.Var[Any]
) -> tuple[rx.Var[str], rx.Var[int]]:
    return (rx.Var(f"{args}.column.key"), rx.Var(f"{args}.rowIdx"))


def order_by_clause(sort_columns: list[dict[str, str]]) -> str:
    return f"ORDER BY {order_by_expression(sort_columns)}" if sort_columns else ""


def order_by_expression(sort_columns: list[dict[str, str]]) -> str:
    return (
        ", ".join(
            (
                f"{sort_column['columnKey']} {sort_column['direction']}"
                for sort_column in sort_columns
            )
        )
        if sort_columns
        else ""
    )


class BaseColumn(PropsBase):
    column_type: str | rx.Var[str] = "AbstractBaseColumn"


class Column(BaseColumn):
    """Definition of a Column"""

    column_type: str | rx.Var[str] = "Column"

    key: str | rx.Var[str]
    """The name of the key used to retrieve the value of this column from a row dictionary"""

    name: str | rx.Var[str]
    """The string to display in the head of this column"""

    frozen: bool | rx.Var[bool] = False
    """Indicates if this column should be pinned and always displayed while other
    un-frozen columns scroll in and out of view"""

    resizable: bool | rx.Var[bool] = False
    """Indicates if this column can be resized by the user"""

    sortable: bool | rx.Var[bool] = False
    """Indicates if this column can be sorted by the user"""

    sort_descending_first: bool | rx.Var[bool] = False
    """Sets the column sort order to be descending instead of ascending the first time the column is sorted"""

    cell_class: str | rx.Var[str] | None = None
    """CSS style class name to use for cells in the body rows of the grid"""

    header_cell_class: str | rx.Var[str] | None = None
    """CSS style class name to use for cells in the header rows of the grid"""

    summary_cell_class: str | rx.Var[str] | None = None
    """CSS style class name to use for cells in the summary rows of the grid"""

    render_cell_function: str | rx.Var[str] | None = None
    """Used for formatting cell information.\n
    The string should evaluate to a JavaScript function that is passed the props argument and returns the formatted value desired\n
    Setting this to None will result in no formatting."""

    render_summary_cell_function: str | rx.Var[str] | None = (
        "default_summary_cell_renderer"
    )
    """Used for formatting summary cell information.\n
    The string should evaluate to a JavaScript function that is passed the props argument and returns the formatted value desired\n
    Setting this to None will result in no formatting and nothing will show up at all, this is why there is a renderer defined by default for at least showing the summary data."""

    width: str | rx.Var[str] | None = "max-content"
    """Use a CSS width value to specify the column width.\n
    E.g. "300px" or "max-content" to auto-size the column to fit the data"""


class ColumnGroup(BaseColumn):
    column_type: str | rx.Var[str] = "ColumnGroup"

    name: str | rx.Var[str]
    header_cell_class: str | rx.Var[str] | None = None
    """CSS style class name to use for cells in the header of the grid"""

    children: list[Column] | rx.Var[list[Column]] = []


class SelectColumn(BaseColumn):
    column_type: str | rx.Var[str] = "SelectColumn"


class ReactDataGrid(rx.Component):
    """ReactDataGrid component."""

    # The React library to wrap.
    library = "react-data-grid"

    # The React component tag.
    tag = "DataGrid"

    # If the tag is the default export from the module, you must set is_default = True.
    # This is normally used when components don't have curly braces around them when importing.
    # is_default = True

    # If you are wrapping another components with the same tag as a component in your project
    # you can use aliases to differentiate between them and avoid naming conflicts.
    # alias = "OtherReactDataGrid"

    # The props of the React component.
    # Note: when Reflex compiles the component to Javascript,
    # `snake_case` property names are automatically formatted as `camelCase`.
    # The prop names may be defined in `camelCase` as well.
    # some_prop: rx.Var[str] = "some default value"
    # some_other_prop: rx.Var[int] = 1

    # By default Reflex will install the library you have specified in the library property.
    # However, sometimes you may need to install other libraries to use a component.
    # In this case you can use the lib_dependencies property to specify other libraries to install.
    # lib_dependencies: list[str] = []

    # Event triggers declaration if any.
    # Below is equivalent to merging `{ "on_change": lambda e: [e] }`
    # onto the default event triggers of parent/base Component.
    # The function defined for the `on_change` trigger maps event for the javascript
    # trigger to what will be passed to the backend event handler function.
    # on_change: rx.EventHandler[lambda e: [e]]

    # To add custom code to your component
    # def _get_custom_code(self) -> str:
    #     return "const customCode = 'customCode';"

    columns: rx.Var[list[BaseColumn]]
    rows: rx.Var[list[dict[str, Any]]]
    top_summary_rows: rx.Var[list[dict[str, Any]]] = []
    bottom_summary_rows: rx.Var[list[dict[str, Any]]] = []

    appearance: rx.Var[Literal["dark", "light"]] = rx.style.resolved_color_mode
    """Appearance can be "dark", or "light".\n
    If it is not present, then it will default to the current color mode"""

    sort_columns: rx.Var[list[dict[str, str]]] = []
    on_sort_columns_change: rx.EventHandler[lambda sort_columns: [sort_columns]] = None

    selected_rows: rx.Var[list[int]] = []
    on_selected_rows_change: rx.EventHandler[set_to_list] = None
    row_key_getter: FunctionVar | None = (
        None  # Used to identify the selected row based on a key in the row data
    )

    on_cell_double_click: rx.EventHandler[on_cell_double_click_handler] = None

    def add_imports(self):
        return {
            "": [
                # 'public' + rx.asset(path="style.css", shared=True),
                "react-data-grid/lib/styles.css",
            ],
            "react-data-grid": "SelectColumn",
        }

    def add_custom_code(self) -> list[str]:
        return [
            "const convert_to_set = (list) => new Set(list)",
            "const convert_to_map = (obj) => new Map(Object.entries(obj))",
            "const default_summary_cell_renderer = ( props ) => props.row[props.column.key]",
            """const fixup_columns = (columns) => {
                for (const column of columns) {
                    if (column.columnType == "SelectColumn") {
                    }
                    else if (column.columnType == "Column") {
                        if (column.renderCellFunction) {
                            column.renderCell = eval(column.renderCellFunction);
                        }
                        if (column.renderSummaryCellFunction) {
                            if (column.renderSummaryCellFunction.trim() === default_summary_cell_renderer) {
                                // Needed because function name gets mangled during compile 
                                column.renderSummaryCell =  default_summary_cell_renderer
                            }
                            else {
                                column.renderSummaryCell = eval(column.renderSummaryCellFunction);
                            }
                        }
                    }
                    else {
                        column.children = fixup_columns(column.children)
                    }
                };
                return columns.map(column => column.columnType == "SelectColumn" ? SelectColumn : column);
            }""",
        ]

    @classmethod
    def create(
        cls,
        *children,
        id: str,
        appearance: rx.Var[Literal["dark", "light"]] = rx.style.resolved_color_mode,
        columns: rx.Var[list[BaseColumn]],
        rows: rx.Var[list[dict[str, Any]]],
        top_summary_rows: rx.Var[list[dict[str, Any]]] = [],
        bottom_summary_rows: rx.Var[list[dict[str, Any]]] = [],
        sort_columns: rx.Var[list[dict[str, str]]] = [],
        on_sort_columns_change: rx.EventHandler[
            lambda sort_columns: [sort_columns]
        ] = None,
        selected_rows: rx.Var[list[int]] = [],
        on_selected_rows_change: rx.EventHandler[set_to_list] = None,
        row_key_getter: FunctionVar | None = None,
        on_cell_double_click: rx.EventHandler[on_cell_double_click_handler] = None,
        **props,
    ) -> rx.Component:
        return super().create(
            *children,
            id=id,
            class_name=rx.cond(appearance == "light", "rdg-light", "rdg-dark"),
            columns=FunctionStringVar("fixup_columns").call(columns),
            rows=rows,
            top_summary_rows=top_summary_rows,
            bottom_summary_rows=bottom_summary_rows,
            sort_columns=sort_columns,
            on_sort_columns_change=on_sort_columns_change,
            selected_rows=FunctionStringVar("convert_to_set").call(selected_rows),
            on_selected_rows_change=on_selected_rows_change,
            row_key_getter=row_key_getter,
            on_cell_double_click=on_cell_double_click,
            **props,
        )


react_data_grid = ReactDataGrid.create
