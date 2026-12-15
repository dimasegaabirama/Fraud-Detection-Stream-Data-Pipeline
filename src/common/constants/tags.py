from pyflink.common import Types
from pyflink.datastream import OutputTag


class SideOutput:
    __side_output = Types.ROW([Types.STRING(), Types.STRING(), Types.PICKLED_BYTE_ARRAY()])

    DEAD_LETTER_TAG = OutputTag("dead_letter", __side_output)
    DUPLICATE_TAG = OutputTag("duplicates", __side_output)
    BLACKLIST_TAG = OutputTag("blacklist", __side_output)
